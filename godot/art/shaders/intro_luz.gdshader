shader_type canvas_item;
// La oscuridad del comienzo, con hasta tres círculos de luz a píxeles gordos.
uniform float oscuro : hint_range(0.0, 1.0) = 1.0;
uniform vec3 luces[3];          // x, y y radio, en unidades de pantalla
uniform vec2 pantalla = vec2(1920.0, 1080.0);
uniform float punto = 4.0;
uniform vec4 tinta : source_color = vec4(0.07, 0.04, 0.12, 1.0);

float bayer(vec2 p) {
	ivec2 i = ivec2(mod(p, 2.0));
	return (float((i.x ^ i.y) * 2 + i.y) + 0.5) / 4.0;
}

void fragment() {
	vec2 q = floor(UV * pantalla / punto);
	float k = 1.0;
	for (int i = 0; i < 3; i++) {
		if (luces[i].z > 0.0) {
			k = min(k, smoothstep(0.45, 1.0, distance((q + 0.5) * punto, luces[i].xy) / luces[i].z));
		}
	}
	k = clamp(floor(k * 5.0 + bayer(q)) / 5.0, 0.0, 1.0);
	COLOR = vec4(tinta.rgb, oscuro * k);
}
