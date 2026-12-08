#!/usr/bin/env python3
"""Generate iOS Shortcuts (.shortcut) for the Philips JointSpace remote.

    python3 scripts/build-shortcuts.py          # -> shortcuts/unsigned/*.shortcut

The output is *unsigned*. iOS 15+ only imports signed shortcuts, so sign them
once on a Mac with scripts/sign-shortcuts.sh, which writes shortcuts/*.shortcut:
the files the web page offers for download.

Every shortcut starts with a Text action holding the TV's IP, with an import
question attached, so Shortcuts asks "¿IP de tu TV?" while installing it.
No dependencies beyond the standard library.
"""
import plistlib
import uuid
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "shortcuts" / "unsigned"
DEFAULT_IP = "192.168.18.10"
OBJ = "￼"  # placeholder char where a variable sits inside a text token


# ---------------------------------------------------------------- tokens
_n = 0


def uid():
    """Deterministic ids so rebuilding doesn't churn the committed files."""
    global _n
    _n += 1
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f"philips-tv-remote/{_n}")).upper()


def text(s):
    return {"Value": {"string": s, "attachmentsByRange": {}},
            "WFSerializationType": "WFTextTokenString"}


def var(name):
    return {"Type": "Variable", "VariableName": name}


def out(action_uuid, name):
    return {"Type": "ActionOutput", "OutputUUID": action_uuid, "OutputName": name}


def attach(ref):
    """A parameter that is exactly one variable / action output."""
    return {"Value": ref, "WFSerializationType": "WFTextTokenAttachment"}


def interp(*parts):
    """Text with embedded variables: interp('http://', var('IP'), ':1925')."""
    s, att = "", {}
    for p in parts:
        if isinstance(p, str):
            s += p
        else:
            att["{%d, 1}" % _u16len(s)] = p  # range is in UTF-16 units
            s += OBJ
    return {"Value": {"string": s, "attachmentsByRange": att},
            "WFSerializationType": "WFTextTokenString"}


def _u16len(s):
    return len(s.encode("utf-16-le")) // 2


# WFItemType: 0 text, 1 dictionary, 2 array, 3 number, 4 boolean
def field(key, value, item_type=0):
    if item_type == 4:
        v = {"Value": bool(value), "WFSerializationType": "WFNumberSubstitutableState"}
    elif isinstance(value, dict) and "WFSerializationType" in value:
        v = value
    else:
        v = text(str(value))
    return {"WFItemType": item_type, "WFKey": text(key), "WFValue": v}


def dict_value(*fields):
    return {"Value": {"WFDictionaryFieldValueItems": list(fields)},
            "WFSerializationType": "WFDictionaryFieldValue"}


# ---------------------------------------------------------------- actions
def act(ident, **params):
    return {"WFWorkflowActionIdentifier": "is.workflow.actions." + ident,
            "WFWorkflowActionParameters": params}


def ip_actions():
    """Text(IP) -> Set variable IP. Index 0 carries the import question."""
    t = uid()
    return [
        act("gettext", UUID=t, WFTextActionText=DEFAULT_IP),
        act("setvariable", WFVariableName="IP", WFInput=attach(out(t, "Text"))),
    ]


def url(path):
    return interp("http://", var("IP"), ":1925/6/" + path)


def post_json(path, body, u=None):
    return act("downloadurl", UUID=u or uid(), WFURL=url(path), WFHTTPMethod="POST",
               WFHTTPBodyType="JSON", WFJSONValues=body, ShowHeaders=False)


def get_json(path, u):
    return act("downloadurl", UUID=u, WFURL=url(path), WFHTTPMethod="GET", ShowHeaders=False)


def send_key(k):
    return post_json("input/key", dict_value(field("key", k)))


# ---------------------------------------------------------------- shortcuts
MENU = [
    ("⏻ Encender / Apagar", "Standby"), ("▲ Arriba", "CursorUp"), ("▼ Abajo", "CursorDown"),
    ("◀ Izquierda", "CursorLeft"), ("▶ Derecha", "CursorRight"), ("OK", "Confirm"),
    ("↩ Atrás", "Back"), ("⌂ Inicio", "Home"), ("☰ Opciones", "Options"),
    ("🔇 Silencio", "Mute"), ("⏯ Play / Pausa", "PlayPause"), ("⏹ Stop", "Stop"),
    ("⏪ Retroceder", "Rewind"), ("⏩ Avanzar", "FastForward"), ("CH +", "ChannelStepUp"),
    ("CH −", "ChannelStepDown"), ("Fuente", "Source"), ("Ver TV", "WatchTV"),
]


def menu_shortcut():
    d, choose, val, grp = uid(), uid(), uid(), uid()
    return ip_actions() + [
        act("dictionary", UUID=d, WFItems=dict_value(*[field(a, b) for a, b in MENU])),
        act("setvariable", WFVariableName="Teclas", WFInput=attach(out(d, "Dictionary"))),
        act("repeat.count", GroupingIdentifier=grp, WFControlFlowMode=0, WFRepeatCount=50),
        act("choosefromlist", UUID=choose, WFInput=attach(var("Teclas")),
            WFChooseFromListActionPrompt="Tecla"),
        act("getvalueforkey", UUID=val, WFGetDictionaryValueType="Value",
            WFDictionaryKey=interp(out(choose, "Chosen Item")), WFInput=attach(var("Teclas"))),
        post_json("input/key", dict_value(field("key", interp(out(val, "Dictionary Value"))))),
        act("repeat.count", GroupingIdentifier=grp, WFControlFlowMode=2),
    ]


def volume_step(delta):
    g, cur, calc = uid(), uid(), uid()
    return ip_actions() + [
        get_json("audio/volume", g),
        act("getvalueforkey", UUID=cur, WFGetDictionaryValueType="Value",
            WFDictionaryKey="current", WFInput=attach(out(g, "Contents of URL"))),
        act("math", UUID=calc, WFInput=attach(out(cur, "Dictionary Value")),
            WFMathOperation="+" if delta > 0 else "-", WFMathOperand=abs(delta)),
        post_json("audio/volume", dict_value(
            field("muted", False, 4),
            field("current", interp(out(calc, "Calculation Result")), 3))),
    ]


def volume_set():
    a = uid()
    return ip_actions() + [
        act("ask", UUID=a, WFAskActionPrompt="¿Volumen? (0–60)", WFInputType="Number"),
        post_json("audio/volume", dict_value(
            field("muted", False, 4),
            field("current", interp(out(a, "Provided Input")), 3))),
    ]


def single(k):
    return ip_actions() + [send_key(k)]


# (file name, actions, icon colour, glyph). Glyph numbers are Shortcuts' icon ids.
SHORTCUTS = [
    ("TV Control",       menu_shortcut(),   4282601983, 59511),
    ("TV Subir volumen", volume_step(+2),   4271458815, 61440),
    ("TV Bajar volumen", volume_step(-2),   4271458815, 61440),
    ("TV Volumen a",     volume_set(),      4271458815, 61440),
    ("TV Apagar",        single("Standby"), 4282601983, 61457),
    ("TV Silencio",      single("Mute"),    4271458815, 61440),
    ("TV Play Pausa",    single("PlayPause"), 4292093695, 61453),
]


def workflow(actions, color, glyph):
    return {
        "WFWorkflowClientVersion": "2302.0.4",
        "WFWorkflowMinimumClientVersion": 900,
        "WFWorkflowMinimumClientVersionString": "900",
        "WFWorkflowIcon": {"WFWorkflowIconStartColor": color, "WFWorkflowIconGlyphNumber": glyph},
        "WFWorkflowTypes": ["NCWidget", "WatchKit"],
        "WFWorkflowInputContentItemClasses": [],
        "WFWorkflowHasShortcutInputVariables": False,
        "WFWorkflowImportQuestions": [{
            "ActionIndex": 0, "Category": "Parameter", "ParameterKey": "WFTextActionText",
            "DefaultValue": DEFAULT_IP, "Text": "¿Cuál es la IP de tu TV Philips?",
        }],
        "WFWorkflowActions": actions,
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, actions, color, glyph in SHORTCUTS:
        p = OUT / f"{name}.shortcut"
        p.write_bytes(plistlib.dumps(workflow(actions, color, glyph), fmt=plistlib.FMT_BINARY))
        print(p.relative_to(OUT.parent.parent))


if __name__ == "__main__":
    main()
