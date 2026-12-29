// Painted wood, felt and brass for the whole game. COLOR = paint, UV.x = how much metal, UV.y = own light.
shader_type spatial;

uniform vec4 tint : source_color = vec4(1.0);
uniform float lift = 0.0;
varying vec3 lp;

float h(vec3 p) { p = fract(p * 0.3183 + 0.1); p *= 17.0; return fract(p.x * p.y * p.z * (p.x + p.y + p.z)); }
float vn(vec3 x) {
	vec3 i = floor(x), f = fract(x);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h(i), h(i + vec3(1, 0, 0)), f.x), mix(h(i + vec3(0, 1, 0)), h(i + vec3(1, 1, 0)), f.x), f.y),
		mix(mix(h(i + vec3(0, 0, 1)), h(i + vec3(1, 0, 1)), f.x), mix(h(i + vec3(0, 1, 1)), h(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() { lp = VERTEX; }

void fragment() {
	vec3 c = pow(COLOR.rgb, vec3(2.2)) * tint.rgb;
	float brush = vn(lp * vec3(1.4, 9.0, 1.4) + 7.0) * 0.6 + vn(lp * vec3(5.0, 22.0, 5.0)) * 0.4;
	float blot = vn(lp * 0.7 + 3.0);
	float m = UV.x;
	c *= mix(0.84 + brush * 0.2 + blot * 0.14, 1.0, m * 0.7);
	vec3 n = normalize(NORMAL);
	float rim = pow(1.0 - clamp(dot(n, normalize(VIEW)), 0.0, 1.0), 3.0);
	// a painted reflection for brass: bright band above, dark waist, warm bounce below
	float band = smoothstep(0.15, 0.55, n.y) * 0.55 + smoothstep(0.86, 0.96, dot(n, normalize(vec3(-0.45, 0.65, 0.6)))) * 1.3 + smoothstep(-0.2, -0.8, n.y) * 0.15;
	ALBEDO = c;
	METALLIC = m * 0.45;
	ROUGHNESS = mix(0.86, 0.34, m);
	SPECULAR = 0.35;
	EMISSION = c * UV.y * 2.2 + c * m * band * 0.55 + c * rim * 0.16 + c * lift;
}
