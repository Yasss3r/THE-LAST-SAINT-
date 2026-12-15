shader_type canvas_item;
// Hit flash: blends the sprite toward a bright colour. Fx.flash_sprite() animates
// `flash` from 1 to 0. `tint` is used for slower states (charging glow, i-frames).
// Brighter than 1.0 on purpose, so the flash still reads in dark, tinted levels.

uniform float flash : hint_range(0.0, 1.0) = 0.0;
uniform vec4 flash_color : source_color = vec4(1.0, 0.97, 0.9, 1.0);
uniform float tint : hint_range(0.0, 1.0) = 0.0;
uniform vec4 tint_color : source_color = vec4(0.94, 0.78, 0.38, 1.0);

void fragment() {
	vec4 c = texture(TEXTURE, UV) * COLOR; // COLOR = modulate (used for blinking)
	vec3 rgb = mix(c.rgb, tint_color.rgb * 1.3, tint * 0.55);
	rgb = mix(rgb, flash_color.rgb * 1.7, flash);
	COLOR = vec4(rgb, c.a);
}
