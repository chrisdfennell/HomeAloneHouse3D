shader_type sky;
// Winter night: deep blue, stars that hold still, a low moon behind thin cloud.
uniform vec3 moon_dir = vec3(-0.45, 0.42, 0.78);

float h(vec3 p) { p = fract(p * vec3(443.897, 441.423, 437.195)); p += dot(p, p.yzx + 19.19); return fract((p.x + p.y) * p.z); }
float n(vec3 p) {
	vec3 i = floor(p), f = fract(p); f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(h(i), h(i + vec3(1,0,0)), f.x), mix(h(i + vec3(0,1,0)), h(i + vec3(1,1,0)), f.x), f.y),
		mix(mix(h(i + vec3(0,0,1)), h(i + vec3(1,0,1)), f.x), mix(h(i + vec3(0,1,1)), h(i + vec3(1,1,1)), f.x), f.y), f.z);
}

void sky() {
	vec3 d = EYEDIR;
	float up = clamp(d.y, 0.0, 1.0);
	vec3 c = mix(vec3(0.075, 0.12, 0.24), vec3(0.010, 0.018, 0.055), pow(up, 0.55));
	vec3 g = d * 190.0, id = floor(g);
	float s = h(id);
	if (s > 0.992) c += vec3(0.8, 0.88, 1.0) * smoothstep(0.42, 0.0, length(fract(g) - 0.5)) * (0.25 + 0.75 * h(id + 7.0)) * smoothstep(0.02, 0.25, d.y);
	vec3 m = normalize(moon_dir);
	float a = dot(d, m);
	float disc = smoothstep(0.99925, 0.9994, a);
	c = mix(c, vec3(1.0, 0.97, 0.88) * (0.95 + 0.35 * n(d * 90.0)), disc);
	c += vec3(0.28, 0.36, 0.55) * (pow(max(a, 0.0), 220.0) * 0.5 + pow(max(a, 0.0), 14.0) * 0.16);
	float cl = n(vec3(d.xz / (d.y + 0.25) * 1.6, 2.0)) * 0.65 + n(vec3(d.xz / (d.y + 0.25) * 4.0, 5.0)) * 0.35;
	c = mix(c, vec3(0.10, 0.14, 0.25), smoothstep(0.52, 0.85, cl) * 0.55 * smoothstep(0.0, 0.2, d.y));
	COLOR = c;
}
