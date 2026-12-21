shader_type spatial;
render_mode unshaded, cull_disabled, shadows_disabled;
varying float strength;
void vertex() {
	float d = fract(INSTANCE_CUSTOM.x + TIME * (0.79 + INSTANCE_CUSTOM.y * 0.32));
	VERTEX.y -= d * 8.4;
	VERTEX.x -= d * 0.29;
	strength = INSTANCE_CUSTOM.z * smoothstep(0.35, 1.1, distance(MODEL_MATRIX[3].xyz - vec3(0.0,d*8.4,0.0), CAMERA_POSITION_WORLD));
}
void fragment() {
	ALBEDO = vec3(0.47,0.75,0.88);
	ALPHA = strength * (.15 + .36 * UV.y);
}
