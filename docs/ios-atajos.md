# Control de la TV Philips con Atajos de iOS

En iPhone y iPad el control web no puede conectarse a la TV cuando se abre desde
GitHub Pages (HTTPS). Más detalle en el README, sección *Where it works*. La app
**Atajos** no tiene esa restricción porque es una app nativa: puede enviar
peticiones `http://` a la TV directamente.

## Instalación con un toque (desde la web)

Abre el control web en el iPhone. Aparece la tarjeta **Atajos para iPhone /
iPad**: toca un atajo y Atajos lo instala, preguntando la IP de tu TV.

Los archivos los genera `scripts/build-shortcuts.py` en
`shortcuts/unsigned/`. iOS solo importa atajos **firmados**, y la firma solo
se puede hacer en un Mac, una única vez:

```sh
sh scripts/sign-shortcuts.sh   # macOS 12+, con sesión de iCloud
git add shortcuts/*.shortcut && git commit -m "signed shortcuts" && git push
```

Mientras no estén firmados, la web los muestra como «no disponible aún».

**Sin Mac:** crea los atajos en el iPhone con la guía de abajo, y en cada uno
pulsa *Compartir → Copiar enlace de iCloud*. Pega cada enlace en el campo
`icloud` de `IOS_SHORTCUTS` en `index.html`: la web enlazará ahí.

## Crearlos a mano

Cada atajo lleva unos 2 minutos.

## Antes de empezar

- Conoce la **IP de la TV**: la que usas en el control web, por ejemplo
  `192.168.18.10`. Conviene fijarla en el router (reserva DHCP) para que no
  cambie.
- La primera vez que ejecutes un atajo, iOS preguntará si *Atajos* puede
  **buscar dispositivos en la red local**: pulsa **Permitir**. Si lo negaste,
  actívalo en *Ajustes → Privacidad y seguridad → Red local → Atajos*.
- La TV tiene que estar encendida o en standby con *control de red* activo
  (igual que con el control web).
- En todos los atajos, cambia `192.168.18.10` por la IP de tu TV.

La API es JointSpace v6: `http://<IP>:1925/6/...`.

---

## 1. «Control TV»: menú con todas las teclas

Un solo atajo que muestra una lista de botones y envía el elegido. Se repite
para poder pulsar varias teclas seguidas sin volver a abrirlo.

Acciones, en orden:

1. **Texto** → `192.168.18.10`
   - Mantén pulsada la salida → *Renombrar* → `IP` (o usa **Definir variable**
     `IP` justo después).
2. **Diccionario**: añade estas entradas, de tipo *Texto* las dos columnas
   (Clave = lo que verás, Valor = tecla de la TV):

   | Clave | Valor |
   |---|---|
   | ⏻ Encender / Apagar | `Standby` |
   | ▲ Arriba | `CursorUp` |
   | ▼ Abajo | `CursorDown` |
   | ◀ Izquierda | `CursorLeft` |
   | ▶ Derecha | `CursorRight` |
   | OK | `Confirm` |
   | ↩ Atrás | `Back` |
   | ⌂ Inicio | `Home` |
   | ☰ Opciones | `Options` |
   | 🔇 Silencio | `Mute` |
   | ⏯ Play / Pausa | `PlayPause` |
   | ⏹ Stop | `Stop` |
   | ⏪ Retroceder | `Rewind` |
   | ⏩ Avanzar | `FastForward` |
   | CH + | `ChannelStepUp` |
   | CH − | `ChannelStepDown` |
   | Fuente | `Source` |
   | Ver TV | `WatchTV` |

   Puedes añadir `Digit0`…`Digit9` si quieres el teclado numérico.
3. **Definir variable** → nombre `Teclas`, valor *Diccionario*.
4. **Repetir** `30` veces. Dentro del bloque:
   1. **Elegir de la lista** → entrada: `Teclas`. Al elegir de un diccionario
      se muestran sus claves. Activa *Seleccionar varios* = **desactivado**.
   2. **Obtener valor del diccionario** → *Obtener* **Valor** para
      **Elemento elegido** en `Teclas`.
   3. **Obtener contenido de URL**
      - URL: `http://` `IP` `:1925/6/input/key`, insertando la variable `IP`
      - Toca *Mostrar más*:
        - Método: **POST**
        - Cuerpo de la solicitud: **JSON**
        - Añadir campo → *Texto* → clave `key`, valor **Valor del diccionario**
5. Fin de **Repetir**.

Para salir del menú, pulsa *Cancelar* / desliza hacia abajo en la lista.

> Las teclas `VolumeUp` / `VolumeDown` existen, pero esta TV las acepta y no
> hace nada (por eso el control web usa `/audio/volume`). Para el volumen usa
> los atajos 2 y 3.

---

## 2. «Subir volumen» / «Bajar volumen»

Lee el volumen actual y lo ajusta. Crea dos atajos iguales, uno con `+ 2` y
otro con `- 2` (o el paso que prefieras).

1. **Texto** → `192.168.18.10` → variable `IP`.
2. **Obtener contenido de URL**
   - URL: `http://` `IP` `:1925/6/audio/volume`
   - Método: **GET**
3. **Obtener valor del diccionario** → *Obtener* **Valor** para `current` en
   *Contenido de la URL*.
4. **Calcular** → *Valor del diccionario* `+` `2` (en «Bajar volumen»: `−` `2`).
5. **Obtener contenido de URL**
   - URL: `http://` `IP` `:1925/6/audio/volume`
   - Método: **POST**, Cuerpo de la solicitud: **JSON**
   - Campo *Booleano* `muted` = **Falso**
   - Campo *Número* `current` = **Resultado del cálculo**

El volumen máximo suele ser 60. La TV ignora valores fuera de rango.

---

## 3. «Volumen a…»: fijar un nivel

1. **Texto** → `192.168.18.10` → variable `IP`.
2. **Solicitar entrada** → tipo **Número**, pregunta «¿Volumen?».
3. **Obtener contenido de URL**
   - URL: `http://` `IP` `:1925/6/audio/volume`
   - Método: **POST**, Cuerpo: **JSON**
   - `muted` (*Booleano*) = **Falso**
   - `current` (*Número*) = **Entrada proporcionada**

Con Siri: «Oye Siri, volumen a…» y dices el número.

---

## 4. Atajos de un solo botón (para widget o Siri)

Para las teclas que más usas (por ejemplo **Apagar TV** o **Silencio**), crea un
atajo con una sola acción:

1. **Obtener contenido de URL**
   - URL: `http://192.168.18.10:1925/6/input/key`
   - Método: **POST**, Cuerpo: **JSON**, campo *Texto* `key` = `Standby`
     (o `Mute`, `PlayPause`…)

Luego:

- **Widget**: mantén pulsada la pantalla de inicio → *Editar* → *Añadir widget* →
  *Atajos*, y elige los atajos.
- **Siri**: el nombre del atajo es la frase («Oye Siri, apagar TV»).
- **Botón de acción** (iPhone 15 Pro y posteriores) o **Centro de control**
  (iOS 18+): asigna el atajo desde Ajustes.

> Encender la TV desde apagado total no funciona por red. `Standby` despierta
> la TV solo si en ella está activado *Encender con Wi-Fi (WoWLAN)* o
> *Encendido por red*. Si no, solo sirve para apagar.

---

## Si no funciona

| Síntoma | Causa probable |
|---|---|
| «No se pudo conectar con el servidor» | IP incorrecta, TV desconectada de la Wi-Fi o iPhone en otra red (datos móviles, red de invitados). |
| Error de permiso / tiempo agotado al primer uso | Falta *Ajustes → Privacidad y seguridad → Red local → Atajos*. |
| Responde pero no pasa nada | Nombre de tecla mal escrito (respeta mayúsculas: `CursorUp`, no `cursorup`). |
| Funcionaba y dejó de hacerlo | La TV cambió de IP. Fíjala en el router. |

Para comprobar la conexión, crea un atajo con **Obtener contenido de URL** `GET
http://<IP>:1925/6/system` y luego **Mostrar resultado**: debe aparecer el
modelo de la TV.
