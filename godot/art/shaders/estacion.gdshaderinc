// Cambia lo verde según la estación. Todo el follaje comparte paleta, así que
// basta con mirar el matiz: tejados, agua, cristales y flores se quedan igual.
uniform int estacion = 0;   // CalendarManager.Season: 2 otoño, 3 invierno

float azar_est(vec2 c) {
	return fract(sin(dot(c, vec2(127.1, 311.7))) * 43758.5453);
}

bool es_verde(vec3 c) {
	return c.g > c.r * 1.06 && c.g > c.b * 1.10 && c.b < 0.66;
}

float luz(vec3 c) {
	return dot(c, vec3(0.30, 0.59, 0.11));
}

// Hierba y suelo. `px` es la coordenada en píxeles de arte.
vec3 suelo_estacion(vec3 c, vec2 px) {
	if (estacion < 2 || !es_verde(c)) {
		return c;
	}
	float l = luz(c);
	float mancha = sin(px.x / 41.0 + 2.0 * sin(px.y / 57.0)) + sin(px.y / 33.0 + 2.0 * sin(px.x / 73.0));
	if (estacion == 3) {
		return mix(vec3(0.42, 0.49, 0.70), vec3(0.93, 0.96, 1.0), smoothstep(0.18, 0.56, l));
	}
	float hoja = azar_est(floor(px / vec2(2.0, 1.0)));
	if (hoja > (mancha > 0.4 ? 0.955 : 0.992)) {
		return hoja > 0.985 ? vec3(0.86, 0.36, 0.22) : vec3(0.93, 0.62, 0.24);
	}
	return mix(vec3(0.30, 0.24, 0.18), vec3(0.80, 0.70, 0.34), smoothstep(0.12, 0.66, l)) * (mancha > 0.4 ? 0.95 : 1.0);
}

// Copas y matas. Los perennes no amarillean.
vec3 hoja_estacion(vec3 c, bool perenne) {
	if (estacion < 2 || !es_verde(c)) {
		return c;
	}
	float l = luz(c);
	if (estacion == 3) {
		return l > 0.49 ? mix(vec3(0.80, 0.87, 0.97), vec3(0.97, 0.99, 1.0), step(0.62, l))
				: mix(c, vec3(l * 0.95, l * 1.12, l * 1.45), 0.65);
	}
	if (perenne) {
		return c;
	}
	return l < 0.40 ? mix(vec3(0.35, 0.15, 0.19), vec3(0.68, 0.28, 0.20), smoothstep(0.22, 0.40, l))
			: mix(vec3(0.87, 0.47, 0.20), vec3(0.98, 0.78, 0.36), smoothstep(0.46, 0.68, l));
}
