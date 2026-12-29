shader_type canvas_item;
// Quien pasea por la villa queda tapado por lo que tiene delante: `capa` guarda
// en azul la fila que pisa cada edificio, copa o farola (ver villa.gdshader).
uniform sampler2D capa : filter_nearest;
uniform vec2 origen = vec2(-2600.0, -820.0);

varying vec2 punto;
varying flat float pies;

void vertex() {
	punto = ((MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy - origen) / 2.0;
	pies = (MODEL_MATRIX[3].y - origen.y) / 2.0;
}

void fragment() {
	ivec2 p = ivec2(floor(punto));
	ivec2 t = textureSize(capa, 0);
	if (p.x >= 0 && p.y >= 0 && p.x < t.x && p.y < t.y
			&& texelFetch(capa, p, 0).b * 255.0 * 4.0 > pies + 4.0) {
		COLOR.a = 0.0;
	}
}
