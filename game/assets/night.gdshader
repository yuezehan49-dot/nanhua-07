shader_type canvas_item;
render_mode unshaded;
uniform bool title = false;
uniform float danger = 0.;
uniform float shock = 0.;
uniform sampler2D screen : hint_screen_texture, repeat_disable, filter_linear;
float noise(vec2 p) {
	vec3 v = fract(vec3(p.xyx)*vec3(0.1031,0.1030,0.0973));
	v += dot(v,v.yzx+33.33);
	return fract((v.x+v.y)*v.z);
}
void fragment(){
	float grain = noise(FRAGCOORD.xy + floor(TIME * 12.0)*11.0);
	vec2 p = UV-0.5;
	float v = smoothstep(.22,.74,length(p*vec2(1.08,.93)));
	float pulse = sin(TIME*(6.8+8.4*danger));
	float strength = danger*(.82+.18*pulse);
	vec2 shift = .004*vec2(sin(TIME*4.),cos(TIME*5.))*strength + shock*.023*vec2(sin(TIME*91.),cos(TIME*75.));
	vec2 uv = .5+p*(1.-.015*strength-.06*shock)+shift;
	vec3 rgb = texture(screen,uv).rgb;
	rgb.r = texture(screen,uv+.008*p*v*strength).r;
	float shade = title ? .025+.87*(1.-smoothstep(.05,.62,UV.x)) : .005;
	rgb = mix(rgb,vec3(.005,.022,.027),min(.98,shade+v*(title?.45:.36)));
	rgb = mix(rgb,vec3(.62,.015,.004),min(.86,v*strength*.79+shock*.25));
	COLOR = vec4(rgb+(grain-.5)*.025,1.);
}
