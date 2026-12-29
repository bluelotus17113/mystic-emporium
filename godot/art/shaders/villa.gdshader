shader_type canvas_item;
// La villa de fondo: es una sola imagen, y `capa` dice qué es cada píxel de arte
// (lo escribe tools/tiles/ciudad.py): rojo = cuánto se mece * 64 + fase,
// verde = 1 agua, 2 luz cálida, 3 magia; azul = fila que pisa / 4.
#include "res://art/shaders/estacion.gdshaderinc"

uniform sampler2D capa : filter_nearest;
uniform float noche = 0.0;

varying vec4 tinte;

void vertex() {
	tinte = COLOR;
}

ivec3 dato(vec2 px) {
	ivec2 t = textureSize(capa, 0);
	ivec2 p = ivec2(px);
	if (p.x < 0 || p.y < 0 || p.x >= t.x || p.y >= t.y) {
		return ivec3(0);
	}
	return ivec3(texelFetch(capa, p, 0).rgb * 255.0 + 0.5);
}

// Píxeles que se corre una copa a esa altura. Las rachas cruzan la villa.
float mece(ivec3 d, vec2 px) {
	float racha = 0.7 + 0.5 * sin(TIME * 0.5 - px.x * 0.008);
	return round(sin(TIME * 1.3 + float(d.r % 64) * 0.4 + px.y * 0.07) * float(d.r / 64) * racha);
}

void fragment() {
	vec2 paso = TEXTURE_PIXEL_SIZE * 2.0;
	vec2 px = floor(UV / paso);
	ivec3 d = dato(px);
	float dx = 0.0;
	if (d.r >= 64) {
		dx = clamp(mece(d, px), -1.0, 1.0);
	} else {   // el borde de una copa vecina que se asoma a este píxel
		for (float s = -1.0; s < 2.0; s += 2.0) {
			ivec3 v = dato(px + vec2(s, 0.0));
			if (v.r >= 64 && v.b >= d.b && clamp(mece(v, px), -1.0, 1.0) == s) {
				dx = s;
			}
		}
	}
	vec4 t = texture(TEXTURE, UV + vec2(dx * paso.x, 0.0));
	// La hierba son tres verdes apagados; lo demás verde son copas y matas.
	bool hierba = distance(t.rgb, vec3(0.302, 0.584, 0.384)) < 0.03
			|| distance(t.rgb, vec3(0.255, 0.502, 0.353)) < 0.03
			|| distance(t.rgb, vec3(0.196, 0.384, 0.282)) < 0.03;
	vec3 c = hierba ? suelo_estacion(t.rgb, px) : hoja_estacion(t.rgb, false);

	if (d.g == 1) {   // la corriente baja hacia el suroeste
		vec2 q = px - floor(TIME * 6.0) * vec2(-0.6, 0.8);
		float r = azar_est(floor(vec2((q.x + q.y / 3.0) / 6.0, q.y / 2.0)));
		if (distance(t.rgb, vec3(0.573, 0.847, 0.933)) < 0.03) {
			c = vec3(0.227, 0.525, 0.706);
		}
		if (r > 0.93) {
			c = r > 0.985 ? vec3(0.85, 0.96, 1.0) : vec3(0.573, 0.847, 0.933);
		}
	} else if (d.g == 2) {   // cada ventana se enciende a su hora
		float encendida = smoothstep(0.0, 0.15, noche - float(d.r % 64) / 64.0 * 0.6);
		c *= mix(vec3(1.0), vec3(1.75, 1.25, 0.62), encendida);
	} else if (d.g == 3) {
		c *= 1.0 + 0.10 * sin(TIME * 2.0 + float(d.r % 64)) + 0.6 * noche;
	}

	// Sombras de nubes, a dos tonos y con el borde en píxeles.
	vec2 n = floor(px / 2.0) * 2.0;
	float nube = sin((n.x - TIME * 5.0) / 97.0 + sin(n.y / 61.0) * 1.3)
			+ sin((n.y * 1.4 + n.x * 0.3 - TIME * 3.0) / 73.0);
	if (d.g < 2) {
		c *= 1.0 - (1.0 - noche) * 0.07 * (step(1.0, nube) + step(1.25, nube));
	}
	COLOR = vec4(c, t.a) * tinte;
}
