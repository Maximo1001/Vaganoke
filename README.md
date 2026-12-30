# Vaganoke

Juego de aventura y combate elemental para navegador (Three.js y WebGL), con aspecto de anime pintado.

**Jugar:** https://maximo1001.github.io/Vaganoke/ · **Visor del buey:** https://maximo1001.github.io/Vaganoke/buey.html

Un guerrero errante se enfrenta a bestias presas de una maldición. No se las mata: se las vence para poder liberarlas. Al empezar se elige bestia (el buey del santuario, la grulla del ocaso, el armiño de la nevada o el ciempiés de las dunas) y bending (Aire, Tierra, Agua o Fuego).

![El dragón de fuego rodea a la grulla](capturas/80_fuego_dragon.jpg)

![El armiño de la nevada](capturas/80_armino_nevada.jpg)

![El ciempiés de las dunas](capturas/90_ciempies_dunas.jpg)

Controles por defecto (se cambian en Configuración): WASD moverse, ratón mirar, F fijar la cámara, C caminar.

| Tecla | Aire | Tierra | Agua | Fuego |
| --- | --- | --- | --- | --- |
| Clic izquierdo | Combo de espada | Combo con la hoja cubierta de piedra | Látigo, anillo y lanza de agua | Tajos en llamas, patadas y puñetazos |
| Espacio | Saltar y planear | Saltar; en el aire, pisar una losa | Saltar; en el aire, chorros | Saltar; mantener en el aire, volar a chorro |
| Mayús | Esquivar; mantener, esfera de aire | Deslizarse; mantener, losa | Deslizarse; mantener, patinar dejando hielo | Fogonazo; mantener, correr dejando fuego |
| Q | Media luna | Peñasco, o la piedra que tengas cerca | Dagas de hielo | Puños de fuego; el tercero es un dragón |
| E | Corriente; en el aire, picado | Pilar; en el aire, meteoro | Géiser; en el aire, cometa de hielo | Despegue; en el aire, meteoro |
| R | Desenvaine | Espinazo de piedra | Ola | Tajo del alba |
| Clic derecho | Escudo | Muro que se queda en el campo | Anillo de agua | Cortina de fuego |
| V | Ojo del tifón | Corazón de la montaña | Luna llena | Sol de medianoche |

Con el clic derecho mantenido el abanico se da la vuelta y salen las formas mayores:

| Tecla | Aire | Tierra | Agua | Fuego |
| --- | --- | --- | --- | --- |
| Clic izquierdo | Palma del vendaval | Alud | Aliento helado | Aliento del dragón |
| Q | Vacío: se traga los remolinos y estalla | Tenaza: dos pilares chocan y explotan | Senda de hielo | Relámpago |
| E | Cabalgar un tornado; el clic dispara | Mano de piedra que sujeta a la bestia | Pulpo | Danza del dragón: la encierra en un anillo |
| R | Cuatro ecos que cortan | Discos que orbitan; cada clic lanza uno | Curación | Corazón de brasas: quema vida a cambio de fuego azul |

Dentro del lago el Agua cambia: Q levanta serpientes, E una tromba que se cabalga, R una marejada, y clic derecho + Q congela el lago entero.

El Fuego se calienta al pegar sin parar: al máximo se vuelve azul y golpea más; parar o recibir lo enfría. La hierba arde de verdad y se propaga con el viento, y si la bestia está en llamas un golpe fuerte la hace estallar.

## Carpetas

- `web`: el juego. Para abrirlo en tu PC: `npm install` y `npm run dev` dentro de esta carpeta.
- `blender`: modelos originales, versiones de juego con esqueleto y animaciones, y los scripts que los generan.
- `arte`: scripts que pintan los iconos y las piezas de la HUD (`python arte/hud.py`). Los iconos y retratos son fotos del propio juego: `arte/estudio` las saca y `arte/sellos.py` las monta.
- `capturas`: imágenes del proceso.

Para volver a exportar un modelo sin abrir Blender: `python blender/scripts/nube.py prota` o `jefe` (necesita el módulo `bpy` 5.3). La grulla se genera con `grulla_b.py`, el armiño con `armino_b.py`, la cabeza del dragón con `dragon.py`, el ciempiés con `ciempies.py`, las piedras con `rocas.py`, y la espada de la derrota con `tumba.py`.

Al subir cambios de `web` a `main`, la página se actualiza sola.

Cuerpo base del protagonista: Human Base Meshes de Blender Studio (CC0).

Tipografías: Yuji Boku y Shippori Mincho (SIL Open Font License 1.1).
