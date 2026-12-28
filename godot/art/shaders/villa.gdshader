shader_type canvas_item;
// La villa de fondo: es una sola imagen con hierba, copas y casas.
#include "res://art/shaders/estacion.gdshaderinc"

varying vec4 tinte;

void vertex() {
	tinte = COLOR;
}

void fragment() {
	vec4 t = texture(TEXTURE, UV);
	vec2 px = floor(UV / TEXTURE_PIXEL_SIZE);
	// La hierba son tres verdes apagados; lo demás verde son copas y matas.
	bool hierba = distance(t.rgb, vec3(0.302, 0.584, 0.384)) < 0.03
			|| distance(t.rgb, vec3(0.255, 0.502, 0.353)) < 0.03
			|| distance(t.rgb, vec3(0.196, 0.384, 0.282)) < 0.03;
	vec3 c = hierba ? suelo_estacion(t.rgb, px) : hoja_estacion(t.rgb, false);
	COLOR = vec4(c, t.a) * tinte;
}
