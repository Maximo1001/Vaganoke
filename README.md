# Vaganoke

Juego de aventura y combate elemental para navegador (Three.js y WebGL), con aspecto de anime pintado.

**Jugar:** https://maximo1001.github.io/Vaganoke/ · **Visor del buey:** https://maximo1001.github.io/Vaganoke/buey.html

Demo jugable: un guerrero que domina el aire se acerca a un buey enorme, dormido en un prado. Tres estacas malditas lo tienen preso. Hay que vencerlo para poder liberarlo.

![El buey y el guerrero](capturas/50_combate.jpg)

Controles por defecto (se cambian en Configuración): WASD moverse, ratón mirar, clic izquierdo atacar, clic derecho escudo, Espacio saltar y planear, Mayús esquivar y correr con el viento, Q media luna, E corriente ascendente (en el aire, picado), R desenvaine, V ojo del tifón, F fijar la cámara, C caminar.

## Carpetas

- `web`: el juego. Para abrirlo en tu PC: `npm install` y `npm run dev` dentro de esta carpeta.
- `blender`: modelos originales, versiones de juego con esqueleto y animaciones, y los scripts que los generan.
- `capturas`: imágenes del proceso.

Para volver a exportar un modelo sin abrir Blender: `python blender/scripts/nube.py prota` o `jefe` (necesita el módulo `bpy` 5.3).

Al subir cambios de `web` a `main`, la página se actualiza sola.

Cuerpo base del protagonista: Human Base Meshes de Blender Studio (CC0).

Tipografías: Yuji Boku y Shippori Mincho (SIL Open Font License 1.1).
