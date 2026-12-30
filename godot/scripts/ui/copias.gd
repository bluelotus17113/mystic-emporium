class_name Copias
## Botón que enseña las copias de la partida y vuelve a la que se elija.


static func boton() -> Button:
	var b := Button.new()
	b.text = "Recuperar una copia"
	b.pressed.connect(func(): _lista(b))
	return b


static func hace(hora: int) -> String:
	var m: int = maxi(0, int(Time.get_unix_time_from_system()) - hora) / 60
	return "hace %d min" % m if m < 60 else "hace %d h" % (m / 60) if m < 1440 else "hace %d días" % (m / 1440)


static func _lista(b: Button) -> void:
	var hay: Array = SaveManager.copias()
	var menu := PopupMenu.new()
	b.add_child(menu)
	for c in hay:
		menu.add_item("%s: día %d, %s monedas%s" % [hace(c.hora), c.dia, NumFormat.short(c.monedas),
			" (partida anterior)" if c.fin else ""])
	if hay.is_empty():
		menu.add_item("Todavía no hay copias: se hace una cada media hora")
		menu.set_item_disabled(0, true)
	menu.index_pressed.connect(func(i: int): _confirmar(b, hay[i]))
	menu.popup_hide.connect(menu.queue_free)
	menu.popup(Rect2i(Vector2i(b.get_global_transform_with_canvas() * Vector2(0, b.size.y)), Vector2i.ZERO))


static func _confirmar(b: Button, c: Dictionary) -> void:
	var d := ConfirmationDialog.new()
	d.title = "Recuperar una copia"
	d.dialog_text = "Volverás al día %d, %s.\nLa partida de ahora se guarda como otra copia.\nEl juego se reinicia." % [c.dia, hace(c.hora)]
	d.ok_button_text = "Volver a esa"
	d.cancel_button_text = "Cancelar"
	b.add_child(d)
	d.confirmed.connect(func(): SaveManager.recuperar(c.ruta))
	d.canceled.connect(d.queue_free)
	d.popup_centered()
