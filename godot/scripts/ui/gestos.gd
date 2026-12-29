class_name Gestos
## Un gesto por estación. Todos dan tres notas de 0 a 2 y se pueden hacer con el ratón
## o solo con Espacio. No saben nada del juego: ToqueMagico les pasa la entrada, los
## dibuja (en puntos de 3 unidades) y cobra la suma.

class Gesto:
	signal nota(saca: int)
	var ayuda: String = ""
	var sonido: StringName = &""
	var tono: float = 1.0          ## de la próxima nota
	var puntos: Array[int] = []
	var tam := Vector2(170, 46)    ## en puntos
	var raton := Vector2(-1, -1)
	var teclado: bool = false      ## se está jugando con Espacio
	var abajo: bool = false
	var t: float = 0.0

	func hecho() -> bool:
		return puntos.size() >= 3

	func suma() -> int:
		return puntos.reduce(func(a, b): return a + b, 0)

	func anota(saca: int) -> void:
		if hecho():
			return
		puntos.append(saca)
		nota.emit(saca)

	func segun(d: float, oro: float, verde: float) -> int:
		return 2 if d <= oro else (1 if d <= verde else 0)

	func mueve(p: Vector2) -> void:
		if p.distance_to(raton) > 0.5:
			teclado = false
		raton = p

	func pulsa(si: bool, con_tecla: bool) -> void:
		teclado = con_tecla
		abajo = si

	func elige(_n: int) -> void:
		pass

	func avanza(_d: float) -> void:
		pass

	func pinta(_c: Callable) -> void:
		pass


## Caldero: seguir la chispa que da vueltas con el cucharón.
class Remover extends Gesto:
	const TRAMO: float = 1.5
	const RADIO := Vector2(34, 15)
	var chispa: float = -PI / 2.0
	var cuchara: float = -PI / 2.0
	var vel: float = 0.0
	var error: float = 0.0
	var espera: float = 1.0        ## para llegar con el ratón

	func _init() -> void:
		ayuda = "Persigue la chispa en círculos (o mantén y suelta Espacio)"
		sonido = &"toque_caldero"

	func giro() -> float:
		return 2.5 + 0.7 * sin(t * 1.7)

	func avanza(d: float) -> void:
		if teclado:
			vel = move_toward(vel, 5.0 if abajo else 0.6, d * 9.0)
			cuchara += vel * d
		elif raton.x >= 0.0:
			cuchara = lerp_angle(cuchara, ((raton - tam * 0.5) / RADIO).angle(), minf(1.0, d * 18.0))
		if espera > 0.0:
			espera -= d
			return
		t += d
		chispa += giro() * d
		error += absf(angle_difference(cuchara, chispa)) * d
		if t >= TRAMO * (puntos.size() + 1):
			var saca: int = segun(error / TRAMO, 0.42, 0.85)
			error = 0.0
			tono = 0.9 + 0.12 * puntos.size()
			anota(saca)

	func pinta(c: Callable) -> void:
		var m: Vector2 = tam * 0.5
		for i in 44:
			var a: float = i * TAU / 44.0
			var p: Vector2 = m + Vector2(cos(a), sin(a)) * RADIO
			c.call(p.x - 2, p.y - 1, 4, 3, Color("3a2058"))
		for i in 26:
			var a: float = i * TAU / 26.0 + cuchara * 0.4
			var p: Vector2 = m + Vector2(cos(a), sin(a)) * RADIO * (0.35 + 0.3 * fposmod(i * 0.37, 1.0))
			c.call(p.x, p.y, 2, 1, Color("6e3aa0"))
		for i in 5:   # estela
			var q: Vector2 = m + Vector2.from_angle(chispa - i * 0.16) * RADIO
			c.call(q.x - 1, q.y - 1, 3 - i / 2, 3 - i / 2, Color(UIPalette.GOLD, 1.0 - i * 0.18))
		var s: Vector2 = m + Vector2.from_angle(cuchara) * RADIO
		c.call(s.x - 3, s.y - 2, 6, 4, UIPalette.INK)
		c.call(s.x - 2, s.y - 1, 4, 2, UIPalette.TEXT)
		for i in 7:
			c.call(s.x + i * 0.6, s.y - 3 - i * 2, 2, 2, Color("bb6a42"))


## Forja: tres martillazos a compás.
class Martillar extends Gesto:
	const YUNQUE: float = 26.0
	const PASO: float = 62.0       ## puntos por segundo
	var golpes: Array[float] = []
	var chispas: float = 0.0

	func _init() -> void:
		ayuda = "Golpea cuando el hierro llegue al yunque"
		sonido = &"toque_forja"
		var cuando: float = 1.3
		for i in 3:
			golpes.append(cuando)
			cuando += [0.55, 0.8, 1.05].pick_random()

	func avanza(d: float) -> void:
		t += d
		chispas = maxf(0.0, chispas - d * 4.0)
		if not hecho() and t > golpes[puntos.size()] + 0.2:
			anota(0)

	func pulsa(si: bool, con_tecla: bool) -> void:
		super(si, con_tecla)
		# Pulsar mucho antes no gasta el golpe: sería castigar los nervios.
		if si and not hecho() and golpes[puntos.size()] - t < 0.4:
			tono = [1.0, 1.0, 1.25][puntos.size()]
			chispas = 1.0
			anota(segun(absf(golpes[puntos.size()] - t), 0.075, 0.17))

	func pinta(c: Callable) -> void:
		var y: float = tam.y * 0.5
		c.call(4, y + 8, tam.x - 8, 1, UIPalette.SURFACE_HI)
		c.call(YUNQUE - 10, y + 5, 20, 4, Color("656a8e"))
		c.call(YUNQUE - 5, y + 9, 10, 6, Color("4d5070"))
		c.call(YUNQUE - 8, y - 13, 16, 18, Color(UIPalette.OK, 0.25))
		c.call(YUNQUE - 4, y - 13, 8, 18, Color(UIPalette.GOLD, 0.4))
		for i in range(puntos.size(), 3):
			var x: float = YUNQUE + (golpes[i] - t) * PASO
			if x < tam.x - 8:
				c.call(x - 5, y - 1, 10, 6, UIPalette.INK)
				c.call(x - 4, y, 8, 4, Color("de8048"))
				c.call(x - 3, y, 5, 1, Color("ffe08a"))
		var h: float = -18.0 * (1.0 - chispas)
		c.call(YUNQUE - 1, y + h - 12, 2, 10, Color("9a5038"))
		c.call(YUNQUE - 6, y + h - 4, 12, 6, Color("c6c9da"))
		if chispas > 0.0:
			for i in 8:
				var p := Vector2.from_angle(-PI * (i + 0.5) / 8.0) * (1.0 - chispas) * 22.0
				c.call(YUNQUE + p.x, y + p.y, 2, 2, UIPalette.GOLD)


## Mesa de encantamiento: repetir tres runas en orden.
class Runas extends Gesto:
	const COLOR: Array[Color] = [Color("6dc2ca"), Color("c89bff"), Color("f5a9b8"), Color("ffe08a")]
	const DIBUJO: Array = [["010", "111", "010", "010"], ["101", "111", "101", "101"], ["110", "011", "110", "011"], ["111", "101", "010", "111"]]
	const VER: float = 0.55
	var orden: Array[int] = []
	var brilla: int = -1
	var brillo: float = 0.0
	var turno: float = 0.0
	var _dicha: int = -1

	func _init() -> void:
		ayuda = "Mira las tres runas y repítelas (clic o teclas 1 a 4)"
		sonido = &"toque_runa"
		orden.assign(range(4))
		orden.shuffle()
		orden.resize(3)

	func mostrando() -> bool:
		return t < 0.4 + VER * 3.0

	func caja(i: int) -> Rect2:
		return Rect2(tam.x * 0.5 - 70 + i * 36, 7, 32, 32)

	func avanza(d: float) -> void:
		t += d
		brillo = maxf(0.0, brillo - d * 3.0)
		if mostrando():
			var i: int = floori((t - 0.4) / VER)
			if i > _dicha and i < 3:
				_dicha = i
				brilla = orden[i]
				brillo = 1.0
			return
		turno += d
		if turno > 3.0:
			turno = 0.0
			anota(0)

	func elige(n: int) -> void:
		if mostrando() or hecho() or n < 0 or n > 3:
			return
		brilla = n
		brillo = 1.0
		tono = 1.0 + 0.25 * n
		var saca: int = 0 if n != orden[puntos.size()] else (2 if turno < 1.5 else 1)
		turno = 0.0
		anota(saca)

	func pulsa(si: bool, con_tecla: bool) -> void:
		super(si, con_tecla)
		if si and con_tecla:       # solo con Espacio: marca la runa por la que va el cursor
			elige(int(turno / 0.7) % 4)
		elif si:
			for i in 4:
				if caja(i).has_point(raton):
					elige(i)

	func pinta(c: Callable) -> void:
		for i in 4:
			var r: Rect2 = caja(i)
			var luz: float = brillo if brilla == i else 0.0
			var cursor: bool = teclado and not mostrando() and int(turno / 0.7) % 4 == i
			c.call(r.position.x, r.position.y, 32, 32, UIPalette.GOLD if cursor else UIPalette.INK)
			c.call(r.position.x + 1, r.position.y + 1, 30, 30, UIPalette.SURFACE.lerp(COLOR[i], luz * 0.75))
			for y in 4:
				for x in 3:
					if DIBUJO[i][y][x] == "1":
						c.call(r.position.x + 8 + x * 6, r.position.y + 5 + y * 6, 5, 5, COLOR[i].lerp(Color.WHITE, luz))


## Escritorio: seguir el trazo con la pluma.
class Trazar extends Gesto:
	const X0: float = 12.0
	const X1: float = 158.0
	const PASO: float = 38.0
	var fase: float = randf() * TAU
	var x: float = X0
	var y: float = 0.0
	var vy: float = 0.0
	var tinta: PackedVector2Array = []
	var error: float = 0.0
	var pasos: int = 0
	var espera: float = 0.9

	func _init() -> void:
		ayuda = "Sigue el trazo con la pluma (Espacio la sube)"
		sonido = &"toque_pluma"
		y = curva(X0)

	func curva(en: float) -> float:
		return 23.0 + 9.0 * sin(en * 0.055 + fase) + 4.0 * sin(en * 0.12 + fase * 2.0)

	func avanza(d: float) -> void:
		if espera > 0.0:
			espera -= d
			return
		x = minf(x + PASO * d, X1)
		if teclado:
			vy = clampf(vy + (-95.0 if abajo else 95.0) * d, -26.0, 26.0)
			y += vy * d
		elif raton.x >= 0.0:
			y = move_toward(y, raton.y, 90.0 * d)
		y = clampf(y, 3.0, tam.y - 3.0)
		tinta.append(Vector2(x, y))
		error += absf(y - curva(x))
		pasos += 1
		if x >= X0 + (X1 - X0) * (puntos.size() + 1) / 3.0 - 0.01:
			tono = 0.95 + 0.08 * puntos.size()
			var saca: int = segun(error / pasos, 3.0, 6.5)
			error = 0.0
			pasos = 0
			anota(saca)

	func pinta(c: Callable) -> void:
		c.call(6, 1, tam.x - 12, tam.y - 2, Color("ead2a6"))
		c.call(6, tam.y - 3, tam.x - 12, 2, Color("cdb08c"))
		var u: float = X0
		while u < X1:
			if int(u) % 6 < 4:
				c.call(u, curva(u) - 1, 2, 2, Color("a8876c"))
			u += 2.0
		for p in tinta:
			c.call(p.x - 1, p.y - 1, 2, 2, Color("54307c") if absf(p.y - curva(p.x)) < 5.0 else Color("a02b63"))
		for i in 8:
			c.call(x + i, y - 1 - i * 2, 2 + int(i > 2) * 2, 2, UIPalette.INK if i == 0 else Color("4098aa"))


## Círculo de invocación: mantener para que crezca y soltar al tocar el anillo.
class Invocar extends Gesto:
	const CRECE: float = 13.0
	var anillo: float = randf_range(10.0, 19.0)
	var radio: float = 0.0
	var ocio: float = 0.0
	var _corta: bool = false

	func _init() -> void:
		ayuda = "Mantén pulsado y suelta al tocar el anillo"
		sonido = &"toque_invocar"

	func avanza(d: float) -> void:
		t += d
		if abajo and not _corta:
			radio += CRECE * d
			ocio = 0.0
			if radio > anillo + 4.0:
				_corta = true
				_cierra(0)
		else:
			ocio += d
			if ocio > 3.0:
				_cierra(0)

	func pulsa(si: bool, con_tecla: bool) -> void:
		var antes: bool = abajo
		super(si, con_tecla)
		if si:
			_corta = false
		elif antes and not _corta and radio > 1.0:
			_cierra(segun(absf(radio - anillo), 1.3, 3.2))

	func _cierra(saca: int) -> void:
		tono = 0.85 + 0.15 * puntos.size()
		radio = 0.0
		ocio = 0.0
		anota(saca)
		anillo = randf_range(10.0, 19.0)

	func _aro(c: Callable, r: float, color: Color, grueso: float) -> void:
		var n: int = maxi(8, int(r * 5.0))
		for i in n:
			var p: Vector2 = tam * 0.5 + Vector2.from_angle(i * TAU / n) * r
			c.call(p.x - grueso * 0.5, p.y - grueso * 0.5, grueso, grueso, color)

	func pinta(c: Callable) -> void:
		_aro(c, 21.5, Color("3a2058"), 1)
		for i in 6:
			var p: Vector2 = tam * 0.5 + Vector2.from_angle(i * TAU / 6.0 + t * 0.3) * 21.5
			c.call(p.x - 1, p.y - 1, 3, 3, Color("6e3aa0"))
		_aro(c, anillo, UIPalette.OK.darkened(0.3), 5)
		_aro(c, anillo, UIPalette.GOLD, 2)
		if radio > 0.5:
			_aro(c, radio, Color("c89bff"), 2)
			_aro(c, radio * 0.5, Color("8e5cc8"), 1)
		c.call(tam.x * 0.5 - 1, tam.y * 0.5 - 1, 3, 3, Color.WHITE)


## Observatorio: mover la lente hasta que la estrella se vea nítida.
class Enfocar extends Gesto:
	var foco: float = 0.0
	var lente: float = 0.5
	var reloj: float = 0.0

	func _init() -> void:
		ayuda = "Mueve la lente y pulsa con la estrella nítida"
		sonido = &"toque_lente"
		_otra()

	func _otra() -> void:
		reloj = 0.0
		var antes: float = foco
		while absf(foco - antes) < 0.2:
			foco = randf_range(0.12, 0.88)

	func avanza(d: float) -> void:
		t += d
		reloj += d
		if teclado:
			lente = pingpong(t * 0.45, 1.0)
		elif raton.x >= 0.0:
			lente = clampf((raton.x - 10.0) / (tam.x - 20.0), 0.0, 1.0)
		if reloj > 4.0:
			_otra()
			anota(0)

	func pulsa(si: bool, con_tecla: bool) -> void:
		var ya: bool = teclado or not con_tecla
		super(si, con_tecla)
		if si and ya and not hecho():      # el primer Espacio solo pone la lente a andar
			tono = 1.0 + 0.12 * puntos.size()
			var saca: int = segun(absf(lente - foco), 0.035, 0.10)
			_otra()
			anota(saca)

	func pinta(c: Callable) -> void:
		c.call(4, 0, tam.x - 8, 36, Color("1d1630"))
		for i in 18:
			c.call(8 + fposmod(i * 53.0, tam.x - 18), 2 + fposmod(i * 17.0, 30.0), 1, 1, Color(1, 1, 1, 0.35))
		var b: float = absf(lente - foco)
		var m := Vector2(tam.x * 0.5, 18)
		var r: float = 2.0 + b * 34.0
		var a: float = clampf(1.0 - b * 1.6, 0.18, 1.0)
		for i in 4:      # cuatro copias que se juntan al enfocar
			var p: Vector2 = m + Vector2.from_angle(i * PI / 2.0 + PI / 4.0) * b * 26.0
			for k in range(-6, 7):
				var g: float = maxf(1.0, r * 0.5 * (1.0 - absf(k) / 7.0))
				c.call(p.x + k - 0.5, p.y - g * 0.5, 1, g, Color(1.0, 0.93, 0.65, a * 0.5))
				c.call(p.x - g * 0.5, p.y + k - 0.5, g, 1, Color(1.0, 0.93, 0.65, a * 0.5))
		if b < 0.035:
			c.call(m.x - 1, m.y - 1, 3, 3, Color.WHITE)
		c.call(10, 41, tam.x - 20, 1, UIPalette.SURFACE_HI)
		c.call(8 + lente * (tam.x - 20), 38, 5, 7, UIPalette.INK)
		c.call(9 + lente * (tam.x - 20), 39, 3, 5, UIPalette.TEXT)


static func para(tipo: int) -> Gesto:
	match tipo:
		GameEnums.StationType.CAULDRON: return Remover.new()
		GameEnums.StationType.MYSTIC_FORGE: return Martillar.new()
		GameEnums.StationType.ENCHANTING_TABLE: return Runas.new()
		GameEnums.StationType.SCRIBE_DESK: return Trazar.new()
		GameEnums.StationType.SUMMONING_CIRCLE: return Invocar.new()
		GameEnums.StationType.ASTRO_OBSERVATORY: return Enfocar.new()
	return null
