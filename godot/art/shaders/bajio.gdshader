shader_type canvas_item;
// Anima el bajío de la isla sin duplicar la textura del patio.
//
// La alternativa obvia —componer cuatro versiones del mapa entero y alternarlas—
// costaba ~57 MB para un efecto de ambiente. Aquí el mapa se compone una sola vez
// y el shader sustituye SOLO las celdas marcadas en la máscara, sacando el píxel
// de un atlas con los cuatro fotogramas. Máscara + atlas suman ~18 KB.

#include "res://art/shaders/estacion.gdshaderinc"

// 1 texel por celda del mapa. R > 0.5 = esa celda es bajío.
uniform sampler2D mascara : filter_nearest, repeat_disable;
// La misma, suavizada: su canal G es la sombra de la hierba.
uniform sampler2D sombra : filter_linear, repeat_disable;
// Los cuatro fotogramas en fila: 64×16.
uniform sampler2D fotogramas : filter_nearest, repeat_disable;
// Tamaño del mapa en celdas, para pasar de UV a coordenada de celda.
uniform vec2 celdas;
uniform float velocidad = 1.4;   // fotogramas por segundo

float azar(vec2 c) {
	return fract(sin(dot(c, vec2(12.9898, 78.233))) * 43758.5453);
}

varying vec4 tinte;

void vertex() {
	tinte = COLOR;
}

void fragment() {
	// COLOR ya llega con la textura aplicada: volver a multiplicar por ella elevaba
	// el mapa al cuadrado (más oscuro y saturado que el mar de fondo, con un corte).
	if (texture(mascara, UV).r > 0.5) {
		vec2 c = UV * celdas;
		vec2 dentro = fract(c);
		// Cada celda va a su aire y la mitad en espejo: sin esto el bajío parpadea a la
		// vez y se le ve la rejilla. Se puede porque ningún rizo toca el borde del tile.
		float suerte = azar(floor(c));
		if (suerte > 0.5) {
			dentro.x = 1.0 - dentro.x;
		}
		float f = floor(mod(TIME * velocidad + suerte * 8.0, 4.0));
		// El 0.999 evita que el filtrado se cuele en el fotograma vecino del atlas.
		vec2 uva = vec2((f + clamp(dentro.x, 0.0, 0.999)) * 0.25, dentro.y);
		COLOR = texture(fotogramas, uva) * tinte;
	} else {
		// Muestreada en el centro de cada píxel de arte, para que el canto sea pixel art.
		vec2 px = (floor(UV / TEXTURE_PIXEL_SIZE) + 0.5) * TEXTURE_PIXEL_SIZE;
		COLOR.rgb = suelo_estacion(COLOR.rgb / max(tinte.rgb, vec3(0.001)), floor(UV / TEXTURE_PIXEL_SIZE)) * tinte.rgb;
		float s = texture(sombra, px).g;
		COLOR.rgb *= s > 0.5 ? 0.86 : (s > 0.475 ? 0.94 : 1.0);
	}
}
