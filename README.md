# Vaganoke

Juego de aventura y combate elemental para navegador (Three.js y WebGL), con aspecto de anime pintado.

**Jugar:** https://maximo1001.github.io/Vaganoke/ · **Visor del buey:** https://maximo1001.github.io/Vaganoke/buey.html

Demo jugable: un guerrero errante se enfrenta a bestias presas de una maldición. No se las mata: se las vence para poder liberarlas. Al empezar se elige bestia (el buey del santuario o la grulla del ocaso) y bending (Aire o Tierra; Agua y Fuego llegarán después).

![La grulla del ocaso](capturas/60_grulla_tierra.jpg)

Controles por defecto (se cambian en Configuración): WASD moverse, ratón mirar, F fijar la cámara, C caminar.

| Tecla | Aire | Tierra |
| --- | --- | --- |
| Clic izquierdo | Combo de espada | Combo con la hoja cubierta de piedra |
| Clic derecho | Escudo de aire | Muro que se queda en el campo; con clic izquierdo, alud |
| Espacio | Saltar y planear | Saltar; en el aire, pisar una losa |
| Mayús | Esquivar; mantener, correr con el viento | Deslizarse; mantener, surfear sobre la piedra |
| Q | Media luna | Lanzar peñascos, o la columna, muro o roca que tengas cerca |
| E | Corriente ascendente; en el aire, picado | Pilar bajo los pies; en el aire, meteoro |
| R | Desenvaine | Espinazo de piedra |
| V | Ojo del tifón | Corazón de la montaña |

## Carpetas

- `web`: el juego. Para abrirlo en tu PC: `npm install` y `npm run dev` dentro de esta carpeta.
- `blender`: modelos originales, versiones de juego con esqueleto y animaciones, y los scripts que los generan.
- `capturas`: imágenes del proceso.

Para volver a exportar un modelo sin abrir Blender: `python blender/scripts/nube.py prota` o `jefe` (necesita el módulo `bpy` 5.3). La grulla se genera con `grulla_b.py` y las piedras con `rocas.py`.

Al subir cambios de `web` a `main`, la página se actualiza sola.

Cuerpo base del protagonista: Human Base Meshes de Blender Studio (CC0).

Tipografías: Yuji Boku y Shippori Mincho (SIL Open Font License 1.1).
