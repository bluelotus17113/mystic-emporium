shader_type canvas_item;
// Árboles y matas del patio con el color de la estación.
#include "res://art/shaders/estacion.gdshaderinc"

uniform bool perenne = false;
varying vec4 tinte;

void vertex() {
	tinte = COLOR;
}

void fragment() {
	vec4 t = texture(TEXTURE, UV);
	COLOR = vec4(hoja_estacion(t.rgb, perenne), t.a) * tinte;
}
