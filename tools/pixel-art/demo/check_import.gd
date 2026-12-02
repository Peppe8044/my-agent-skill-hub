extends SceneTree


func _initialize() -> void:
	var sprite := ResourceLoader.load("res://creature.png", "Texture2D") as Texture2D
	var sheet := ResourceLoader.load("res://creature-sheet.png", "Texture2D") as Texture2D
	if not sprite is CompressedTexture2D or not sheet is CompressedTexture2D:
		fail("PNG textures did not load through the importer")
		return
	var sprite_image := sprite.get_image()
	var sheet_image := sheet.get_image()
	if not valid_image(sprite_image, Vector2i(32, 32)) or not valid_image(sheet_image, Vector2i(128, 32)):
		fail("unexpected size or alpha channel")
		return
	var frames := SpriteFrames.new()
	for index in range(4):
		var image := sheet_image.get_region(Rect2i(index * 32, 0, 32, 32))
		if not valid_alpha(image) or (index == 0 and image.get_data() != sprite_image.get_data()):
			fail("invalid frame " + str(index))
			return
		var atlas := AtlasTexture.new()
		atlas.atlas = sheet
		atlas.region = Rect2(index * 32, 0, 32, 32)
		frames.add_frame("default", atlas)
	if frames.get_frame_count("default") != 4:
		fail("unexpected frame count")
		return
	print("PIXEL_ART_OK: 32x32, 128x32, RGBA, four imported atlas frames")
	quit(0)


func valid_image(image: Image, size: Vector2i) -> bool:
	return image != null and image.get_size() == size and image.get_format() == Image.FORMAT_RGBA8


func valid_alpha(image: Image) -> bool:
	var bounds := image.get_used_rect()
	return bounds.has_area() and image.detect_alpha() != Image.ALPHA_NONE


func fail(message: String) -> void:
	push_error(message)
	quit(1)
