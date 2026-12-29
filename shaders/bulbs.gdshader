shader_type spatial;
render_mode unshaded, shadows_disabled;
// Small warm bulbs. INSTANCE_CUSTOM: x = when it comes on along the house, y = its own shade.
uniform float run = 1.1;
uniform float power = 3.2;
varying float lit;
varying float shade;

void vertex() {
	lit = smoothstep(INSTANCE_CUSTOM.x, INSTANCE_CUSTOM.x + 0.03, run);
	shade = INSTANCE_CUSTOM.y;
	// Never thinner than about two pixels, or far bulbs would crawl and blink as you walk. Light spread over more area is dimmer.
	float d = length((MODELVIEW_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz);
	float pixel = 2.0 * d / (abs(PROJECTION_MATRIX[1][1]) * VIEWPORT_SIZE.y);
	VERTEX *= max(1.0, pixel * 2.4 / 0.026);
}

void fragment() {
	vec3 warm = mix(vec3(1.0, 0.26, 0.035), vec3(1.0, 0.40, 0.09), shade);
	float core = pow(clamp(dot(NORMAL, VIEW), 0.0, 1.0), 2.0);
	ALBEDO = mix(vec3(0.006, 0.005, 0.005), warm * power * (0.45 + core), lit);
}
