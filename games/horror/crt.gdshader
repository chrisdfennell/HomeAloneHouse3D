// A small old monitor: 32 colors with ordered dithering, a little curve, soft scan lines. "crt" turns the glass effects down to nothing.
shader_type canvas_item;

uniform sampler2D screen : filter_nearest, repeat_disable;
uniform vec2 res = vec2(427.0, 240.0);
uniform float crt = 0.6;
uniform float bright = 1.0;

const vec3 PAL[32] = {
	vec3(0.012, 0.016, 0.031), vec3(0.031, 0.051, 0.075), vec3(0.051, 0.086, 0.114), vec3(0.075, 0.129, 0.153),
	vec3(0.102, 0.180, 0.200), vec3(0.137, 0.243, 0.255), vec3(0.196, 0.329, 0.325), vec3(0.282, 0.439, 0.416),
	vec3(0.404, 0.573, 0.522), vec3(0.569, 0.725, 0.639), vec3(0.773, 0.886, 0.780), vec3(0.949, 0.980, 0.906),
	vec3(0.063, 0.047, 0.043), vec3(0.118, 0.086, 0.071), vec3(0.188, 0.133, 0.102), vec3(0.278, 0.196, 0.137),
	vec3(0.392, 0.278, 0.180), vec3(0.522, 0.384, 0.235), vec3(0.667, 0.518, 0.318), vec3(0.812, 0.671, 0.435),
	vec3(0.925, 0.824, 0.608), vec3(0.878, 0.600, 0.200), vec3(0.671, 0.388, 0.118), vec3(0.435, 0.220, 0.086),
	vec3(0.340, 0.090, 0.075), vec3(0.560, 0.150, 0.110), vec3(0.200, 0.280, 0.120), vec3(0.380, 0.500, 0.200),
	vec3(0.620, 0.760, 0.320), vec3(0.110, 0.110, 0.120), vec3(0.230, 0.230, 0.235), vec3(0.420, 0.420, 0.410)
};

float bayer(ivec2 p) {
	int x = p.x & 3, y = p.y & 3;
	int v = ((x ^ y) & 1) * 8 + (y & 1) * 4 + (((x ^ y) >> 1) & 1) * 2 + ((y >> 1) & 1);
	return (float(v) + 0.5) / 16.0 - 0.5;
}

void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	q *= 1.0 + crt * 0.028 * q.yx * q.yx;
	vec2 uv = q * 0.5 + 0.5;
	vec3 c = vec3(0.0);
	if (uv.x >= 0.0 && uv.y >= 0.0 && uv.x < 1.0 && uv.y < 1.0) {
		ivec2 px = ivec2(uv * res);
		vec3 s = texelFetch(screen, px, 0).rgb;
		s = pow(s, vec3(1.0 / bright));
		s += bayer(px) * 0.055 * smoothstep(0.0, 0.08, max(s.r, max(s.g, s.b)));
		float best = 9.0;
		for (int i = 0; i < 32; i++) {
			vec3 e = (s - PAL[i]) * vec3(0.9, 1.2, 0.75);
			float d = dot(e, e);
			if (d < best) { best = d; c = PAL[i]; }
		}
		vec2 f = fract(uv * res);
		c *= 1.0 - crt * 0.22 * smoothstep(0.5, 1.0, abs(f.y - 0.5) * 2.0);
		c *= 1.0 + crt * 0.10;
		c *= 1.0 - crt * 0.35 * smoothstep(0.6, 1.9, dot(q, q));
	}
	COLOR = vec4(c, 1.0);
}
