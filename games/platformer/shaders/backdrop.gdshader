shader_type sky;
uniform vec4 top : source_color = vec4(0.03, 0.05, 0.14, 1.0);
uniform vec4 mid : source_color = vec4(0.12, 0.17, 0.36, 1.0);
uniform vec4 low : source_color = vec4(0.4, 0.45, 0.66, 1.0);
uniform float stars = 1.0;
float h2(vec2 p) { return fract(sin(dot(p, vec2(41.3, 289.1))) * 43758.5); }
void sky() {
	float y = EYEDIR.y;
	vec3 c = mix(low.rgb, mid.rgb, smoothstep(-0.15, 0.18, y));
	c = mix(c, top.rgb, smoothstep(0.1, 0.75, y));
	if (stars > 0.0 && y > 0.02) {
		vec2 uv = vec2(atan(EYEDIR.x, EYEDIR.z) * 22.0, y * 30.0);
		vec2 g = floor(uv), f = fract(uv) - 0.5;
		float r = h2(g);
		vec2 o = vec2(h2(g + 3.0), h2(g + 7.0)) * 0.6 - 0.3;
		vec2 q = abs(f - o);
		// four-pointed, like cut paper
		float s = 1.0 - smoothstep(0.02, 0.07 + r * 0.05, q.x + q.y + 3.0 * min(q.x, q.y));
		c += vec3(1.0, 0.9, 0.7) * s * step(0.86, r) * stars * smoothstep(0.02, 0.25, y);
	}
	COLOR = c;
}
