# Vaganoke

Juego de aventura y combate elemental para navegador (Three.js y WebGL), con aspecto de anime pintado.

**Jugar:** https://maximo1001.github.io/Vaganoke/ · **Visor del buey:** https://maximo1001.github.io/Vaganoke/buey.html

Un guerrero errante se enfrenta a bestias presas de una maldición. No se las mata: se las vence para poder liberarlas. Al empezar se elige bestia (el buey del santuario o la grulla del ocaso) y bending (Aire, Tierra o Agua; Fuego llegará después).

![Agua en el lago de la grulla](capturas/70_agua_lago.jpg)

Controles por defecto (se cambian en Configuración): WASD moverse, ratón mirar, F fijar la cámara, C caminar.

| Tecla | Aire | Tierra | Agua |
| --- | --- | --- | --- |
| Clic izquierdo | Combo de espada | Combo con la hoja cubierta de piedra | Látigo, anillo y lanza de agua |
| Espacio | Saltar y planear | Saltar; en el aire, pisar una losa | Saltar; en el aire, chorros |
| Mayús | Esquivar; mantener, esfera de aire | Deslizarse; mantener, losa | Deslizarse; mantener, patinar dejando hielo |
| Q | Media luna | Peñasco, o la piedra que tengas cerca | Dagas de hielo |
| E | Corriente; en el aire, picado | Pilar; en el aire, meteoro | Géiser; en el aire, cometa de hielo |
| R | Desenvaine | Espinazo de piedra | Ola |
| Clic derecho | Escudo | Muro que se queda en el campo | Anillo de agua |
| V | Ojo del tifón | Corazón de la montaña | Luna llena |

Con el clic derecho mantenido el abanico se da la vuelta y salen las formas mayores:

| Tecla | Aire | Tierra | Agua |
| --- | --- | --- | --- |
| Clic izquierdo | Palma del vendaval | Alud | Aliento helado |
| Q | Vacío: se traga los remolinos y estalla | Tenaza: dos pilares chocan y explotan | Senda de hielo |
| E | Cabalgar un tornado; el clic dispara | Mano de piedra que sujeta a la bestia | Pulpo |
| R | Cuatro ecos que cortan | Discos que orbitan; cada clic lanza uno | Curación |

Dentro del lago el Agua cambia: Q levanta serpientes, E una tromba que se cabalga, R una marejada, y clic derecho + Q congela el lago entero.

## Carpetas

- `web`: el juego. Para abrirlo en tu PC: `npm install` y `npm run dev` dentro de esta carpeta.
- `blender`: modelos originales, versiones de juego con esqueleto y animaciones, y los scripts que los generan.
- `arte`: scripts que pintan los iconos y las piezas de la HUD (`python arte/hud.py`).
- `capturas`: imágenes del proceso.

Para volver a exportar un modelo sin abrir Blender: `python blender/scripts/nube.py prota` o `jefe` (necesita el módulo `bpy` 5.3). La grulla se genera con `grulla_b.py` las piedras con `rocas.py`, y la espada de la derrota con `tumba.py`.

Al subir cambios de `web` a `main`, la página se actualiza sola.

Cuerpo base del protagonista: Human Base Meshes de Blender Studio (CC0).

Tipografías: Yuji Boku y Shippori Mincho (SIL Open Font License 1.1).
