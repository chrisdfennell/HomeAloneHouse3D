shader_type spatial;
// A picture tube inside the house: the picture glows behind curved, slightly dusty glass that mirrors the room.
uniform sampler2D tex : source_color, filter_linear;
uniform sampler2D dust : filter_linear_mipmap, repeat_enable;
uniform float power = 1.0;
uniform float bright = 1.0;
uniform vec3 tint = vec3(1.0);
uniform float lines = 240.0;
uniform float aspect = 1.0; // picture aspect / screen aspect

void fragment() {
	vec2 uv = UV; // glTF already counts from the top
	vec2 p = (uv - 0.5) * vec2(1.0, aspect) * 1.03;
	float in_box = step(abs(p.y), 0.5) * step(abs(p.x), 0.5);
	vec3 c = texture(tex, p + 0.5).rgb * in_box;
	float far = clamp(fwidth(uv.y) * lines * 2.0, 0.0, 1.0);
	c *= mix(0.88 + 0.12 * sin(uv.y * lines * 6.28318), 0.88, far);
	vec2 e = abs(uv - 0.5) * 2.0;
	c *= 1.0 - 0.45 * pow(max(e.x, e.y), 5.0);
	float d = texture(dust, uv * vec2(1.6, 0.9)).g;
	float film = smoothstep(0.35, 0.9, d);
	ALBEDO = mix(vec3(0.010, 0.012, 0.012), vec3(0.20, 0.19, 0.17), 0.05 + 0.10 * film + 0.10 * pow(max(e.x, e.y), 10.0));
	ROUGHNESS = mix(0.07, 0.30, film * 0.6);
	SPECULAR = 0.5;
	EMISSION = c * tint * bright * smoothstep(0.0, 1.0, power);
}
