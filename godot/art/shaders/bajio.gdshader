shader_type canvas_item;
// Mueve el agua de la isla sin duplicar su textura: donde el dibujo lleva EXACTAMENTE
// el color del bajío pone el oleaje, y donde lleva el de la cascada, agua cayendo.
// Los dos colores están en tools/tiles/isla.py (AGUA y CASCADA).

#include "res://art/shaders/estacion.gdshaderinc"

const vec3 AGUA = vec3(82.0, 185.0, 254.0) / 255.0;
const vec3 CASCADA = vec3(92.0, 196.0, 254.0) / 255.0;
// Los cuatro fotogramas en fila: 64×16.
uniform sampler2D fotogramas : filter_nearest, repeat_disable;
uniform float velocidad = 1.4;   // fotogramas por segundo

float azar(vec2 c) {
	return fract(sin(dot(c, vec2(12.9898, 78.233))) * 43758.5453);
}

varying vec4 tinte;
varying vec2 mundo;   // la isla va a trozos: por coordenada de mundo no se ven las juntas

void vertex() {
	tinte = COLOR;
	mundo = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

void fragment() {
	// COLOR ya llega con la textura aplicada: volver a multiplicar por ella elevaba
	// el mapa al cuadrado (más oscuro y saturado que el mar de fondo, con un corte).
	vec3 c = texture(TEXTURE, UV).rgb;
	vec2 px = floor(mundo / 2.0);   // un píxel de arte = 2 unidades
	if (distance(c, AGUA) < 0.004) {
		vec2 celda = floor(px / 16.0);
		vec2 dentro = fract(mundo / 32.0);
		// Cada celda va a su aire y la mitad en espejo: sin esto el bajío parpadea a la
		// vez y se le ve la rejilla. Se puede porque ningún rizo toca el borde del tile.
		float suerte = azar(celda);
		if (suerte > 0.5) {
			dentro.x = 1.0 - dentro.x;
		}
		float f = floor(mod(TIME * velocidad + suerte * 8.0, 4.0));
		// El 0.999 evita que el filtrado se cuele en el fotograma vecino del atlas.
		COLOR = texture(fotogramas, vec2((f + clamp(dentro.x, 0.0, 0.999)) * 0.25, dentro.y)) * tinte;
	} else if (distance(c, CASCADA) < 0.004) {
		float hilo = azar(vec2(px.x, 3.0));
		float cae = azar(vec2(px.x, floor((px.y - floor(TIME * (34.0 + hilo * 16.0))) / 7.0)));
		COLOR.rgb = (cae > 0.72 ? vec3(0.96, 1.0, 0.98) : (cae > 0.35 ? vec3(0.62, 0.86, 1.0) : c)) * tinte.rgb;
	} else {
		COLOR.rgb = suelo_estacion(c, px) * tinte.rgb;
	}
}
