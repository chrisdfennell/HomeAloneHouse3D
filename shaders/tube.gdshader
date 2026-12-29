shader_type canvas_item;
// The same picture full screen. amount 0 = clean, 1 = tired old monitor.
uniform float amount = 0.2;
uniform vec3 tint = vec3(1.0);

void fragment() {
	vec2 q = UV * 2.0 - 1.0;
	q *= 1.0 + amount * 0.045 * dot(q.yx, q.yx);
	vec2 uv = q * 0.5 + 0.5;
	float inside = step(0.0, uv.x) * step(uv.x, 1.0) * step(0.0, uv.y) * step(uv.y, 1.0);
	float s = amount * 0.0011;
	vec3 c = vec3(texture(TEXTURE, uv + vec2(s, 0.0)).r, texture(TEXTURE, uv).g, texture(TEXTURE, uv - vec2(s, 0.0)).b);
	c *= 1.0 - amount * 0.16 * (0.5 + 0.5 * sin(uv.y * 360.0 * 6.28318));
	c *= 1.0 - (0.15 + amount * 0.45) * pow(length(q) * 0.72, 4.0);
	COLOR = vec4(c * mix(vec3(1.0), tint, amount) * inside, 1.0);
}
