shader_type canvas_item;
// El emporio por fuera. Deja ver lo que la villa tiene delante (farolas, puestos)
// con la misma capa que villa_gente.gdshader, y enciende las ventanas de noche.
#include "res://art/shaders/estacion.gdshaderinc"

uniform sampler2D capa : filter_nearest;
uniform vec2 origen = vec2(-2600.0, -820.0);
uniform float base = 534.0;   // fila que pisa, en píxeles de la villa
uniform float noche = 0.0;

varying vec2 punto;
varying vec4 tinte;

void vertex() {
	punto = ((MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy - origen) / 2.0;
	tinte = COLOR;
}

bool es(vec3 c, vec3 luz_) {
	return distance(c, luz_) < 0.02;
}

void fragment() {
	vec4 t = texture(TEXTURE, UV);
	vec3 c = hoja_estacion(t.rgb, false);
	if (es(t.rgb, vec3(0.851, 0.471, 0.227)) || es(t.rgb, vec3(1.0, 0.722, 0.306))
			|| es(t.rgb, vec3(1.0, 0.878, 0.541)) || es(t.rgb, vec3(1.0, 0.965, 0.812))) {
		c *= mix(vec3(1.0), vec3(1.75, 1.3, 0.75), noche);
	} else if (es(t.rgb, vec3(0.573, 0.910, 0.753)) || es(t.rgb, vec3(0.961, 1.0, 0.910))) {
		c *= 1.0 + 0.6 * noche;
	}
	ivec2 p = ivec2(floor(punto));
	ivec2 n = textureSize(capa, 0);
	float a = t.a;
	if (p.x >= 0 && p.y >= 0 && p.x < n.x && p.y < n.y
			&& texelFetch(capa, p, 0).b * 255.0 * 4.0 > base + 4.0) {
		a = 0.0;
	}
	COLOR = vec4(c, a) * tinte;
}
