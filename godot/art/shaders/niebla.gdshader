shader_type canvas_item;
render_mode unshaded;
// Lo que nadie ha visto, en negro. La máscara lleva un punto por cada 64 unidades; el
// borde se rompe a puntos para que sea del mismo dibujo que el resto.
uniform sampler2D mascara : filter_linear, repeat_disable;
uniform vec2 origen;
uniform vec2 tam;
uniform vec3 negro : source_color = vec3(0.035, 0.027, 0.055);
uniform float punto = 8.0;

varying vec2 mundo;

float azar(vec2 c) {
	return fract(sin(dot(c, vec2(127.1, 311.7))) * 43758.5453);
}

void vertex() {
	mundo = (MODEL_MATRIX * vec4(VERTEX, 0.0, 1.0)).xy;
}

void fragment() {
	vec2 p = floor(mundo / punto);
	float v = texture(mascara, ((p + 0.5) * punto - origen) / tam).r;
	v += 0.05 * sin(p.x * 0.19 + TIME * 0.7 + 2.0 * sin(p.y * 0.13)) * step(0.02, v) * step(v, 0.98);
	v += (azar(p) - 0.5) * 0.16 * step(0.02, v) * step(v, 0.98);
	float a = v < 0.42 ? 1.0 : (v < 0.58 ? 0.78 : (v < 0.74 ? 0.42 : 0.0));
	COLOR = vec4(negro, a);
}
