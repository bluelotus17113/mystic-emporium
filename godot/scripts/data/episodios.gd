class_name Episodios
extends Object
## Los episodios de novela visual: uno por cliente, al cerrar su tercer encargo y con
## cierta reputación. Quien los pone en escena es Episodio.
##
## Cada frase: [quién, gesto (Bocadillo), pose, texto, respuestas?]. Quién: M la maga,
## C el cliente, N nadie (se cuenta). Cada respuesta: [lo que se pulsa, sus frases].
## [SI, [frases, frases]] sigue por lo que se contestó; [PAGINA] es la hoja del libro de
## la abuela (solo en tres), y [REACCION] lo que dice la maga, que depende de cuántas hojas lleva. [VISTE, skin] cambia el dibujo del cliente; vacío, lo esconde.

const M := &"maga"
const C := &"cliente"
const N := &"nadie"
const SI := &"si"
const PAGINA := &"pagina"
const REACCION := &"reaccion"
const VISTE := &"viste"

const NORMAL := Bocadillo.NORMAL
const ALEGRE := Bocadillo.ALEGRE
const SORPRESA := Bocadillo.SORPRESA
const PIENSA := Bocadillo.PIENSA
const ORGULLO := Bocadillo.ORGULLO
const RUBOR := Bocadillo.RUBOR
const DEDO := 0
const LIBRO := 1
const POCION := 2

## Los que traen una hoja del libro de la abuela; los demás están en la carpeta episodios.
const CON_HOJA: Dictionary = {
	# Tomás: 0 brazos en jarras, 1 con la carta, 2 con el nabo tallado.
	&"npc_aldeano": {
		"titulo": "Algo que no sea un nabo", "lugar": "El camino del huerto, al caer la tarde",
		"fondo": "camino", "musica": &"camino", "rep": 1000, "recuerdo": &"deco_nabo_tallado",
		"queda": ["Le leyó las cuatro hojas. Aún se despiden con un «agítese antes de usar».",
			"Primero fue el abrazo. Las hojas las leyeron juntos, después de cenar."],
		"pagina": ["Para recibir a quien vuelve", "Una silla.\nAlgo caliente.\nY no preguntar por qué ha tardado."],
		"guion": [
			[N, 0, 0, "Tomás lleva una hora yendo del huerto al camino y del camino al huerto."],
			[M, SORPRESA, DEDO, "¡Tomás! Vas a hacer un surco. ¿No llegaba hoy tu hija?"],
			[C, RUBOR, 0, "Hoy. En el carro de las seis. Siete años sin verla, y voy y planto los nabos torcidos."],
			[M, ALEGRE, DEDO, "Eso no lo va a mirar nadie."],
			[C, PIENSA, 0, "Inés sí. Inés se fija en todo. Salió a su madre."],
			[C, NORMAL, 1, "Le he escrito un discurso. Yo solo, ¿eh? Con las letras que aprendí de tus etiquetas."],
			[M, SORPRESA, LIBRO, "¿De mis etiquetas? A ver… «Querida Inés: agítese antes de usar»."],
			[C, RUBOR, 1, "Es que de las otras palabras no me sé tantas."],
			[M, ALEGRE, LIBRO, "Tomás, es lo más bonito que he leído este año."],
			[C, PIENSA, 1, "Son cuatro hojas. Lo de la cosecha mala, lo del tejado, lo de por qué no fui a verla."],
			[C, RUBOR, 1, "Lo de por qué no fui lo he escrito tres veces. No queda bien de ninguna manera."],
			[M, PIENSA, LIBRO, "¿Y por qué no fuiste?"],
			[C, NORMAL, 0, "Por vergüenza. Ella en la capital, con sus libros. Y yo sin saber leer sus cartas."],
			[C, NORMAL, 0, "Las guardaba todas. Le contestaba con nabos. Un saco cada otoño."],
			[N, 0, 0, "Se quedan un rato callados. Huele a tierra mojada y a algo que se está quemando un poco."],
			[M, SORPRESA, DEDO, "Tomás. ¿Qué tienes al fuego?"],
			[C, SORPRESA, 0, "¡La sopa!"],
			[N, 0, 0, "Entre los dos la salvan. Casi toda."],
			[M, ALEGRE, POCION, "Un chorrito de agua de luna y ni se nota. ¿De qué es?"],
			[C, RUBOR, 0, "…De nabo."],
			[C, SORPRESA, 1, "Ya se oye el carro. ¿Qué hago con las hojas? ¿Se lo leo?", [
				["Léeselo entero", [
					[M, NORMAL, LIBRO, "Enterito. Con las etiquetas y todo. Lleva siete años esperando carta."],
					[C, ORGULLO, 1, "Enterito, pues. Si me atasco, me haces una seña."]]],
				["Guárdalo y abrázala", [
					[M, NORMAL, DEDO, "Al bolsillo. Primero los brazos, luego las hojas."],
					[C, NORMAL, 0, "Los brazos. Eso sé hacerlo sin apuntes."]]]]],
			[N, 0, 0, "El carro se para. Baja una mujer con un baúl y las botas llenas de barro, y mira el huerto."],
			[N, 0, 0, "—Los has plantado torcidos —dice Inés."],
			[SI, [
				[[N, 0, 0, "Tomás saca las hojas. Lee en voz alta, despacito, con el dedo. Nadie le mete prisa."],
					[N, 0, 0, "Al llegar a «agítese antes de usar», Inés ya está llorando de risa. Y de lo otro."]],
				[[N, 0, 0, "Tomás no dice nada. Abre los brazos. El baúl se cae al barro, y ahí se queda."],
					[N, 0, 0, "Las cuatro hojas se arrugan en el bolsillo. Habrá tiempo después de cenar."]]]],
			[N, 0, 0, "Inés le ha traído un regalo. Viene en papel de la capital, con lazo."],
			[C, SORPRESA, 2, "Es… es un nabo."],
			[C, RUBOR, 2, "Tallado. Con mi cara. Lo ha hecho ella."],
			[M, ALEGRE, DEDO, "Clavadito. Hasta en lo de arriba."],
			[C, ALEGRE, 2, "Aprendió a tallar con los sacos de cada otoño. Dice que eran muchos para comérselos."],
			[C, NORMAL, 0, "Espera, no te vayas. Tengo una cosa que creo que es tuya."],
			[C, PIENSA, 1, "La primera dueña me dio esta hoja cuando nació Inés. «Guárdala hasta que sepas leerla»."],
			[C, ORGULLO, 1, "Y ayer la leí."],
			[PAGINA], [REACCION],
			[C, ALEGRE, 2, "Inés ha tallado dos. Este es para tu tienda. Y quédate a cenar, anda, que hay de sobra."],
			[N, 0, 0, "La sopa sabe un poco a humo. Repiten todos."],
		],
	},
	# Laúdez: 0 con el laúd, 1 con el laúd y el dedo en alto, 2 sin laúd.
	&"npc_bardo": {
		"titulo": "La rima que falta", "lugar": "El emporio, después de cerrar",
		"fondo": "tienda", "musica": &"consuelo", "rep": 4000, "recuerdo": &"deco_partitura",
		"queda": ["Ahora entra siempre diciendo «¡por fin!». Y rima «caldero» con «te espero».",
			"Ahora se va un minuto antes de cerrar. Y rima «caldero» con «te espero»."],
		"pagina": ["Nana para mi nieta", "Apago la vela, dejo el caldero.\nDuérmete tranquila, que yo te espero.\n\n(Con esta se duerme. Con las otras, no.)"],
		"guion": [
			[N, 0, 0, "Ya está echado el cerrojo. Queda una vela en el mostrador y un bardo que no se ha ido."],
			[M, PIENSA, LIBRO, "Laúdez, hemos cerrado hace un rato."],
			[C, ORGULLO, 1, "¡Las canciones no cierran! Estoy componiendo la tuya. Bueno, la de la tienda."],
			[M, RUBOR, DEDO, "¿Una canción? ¿Del emporio?"],
			[C, ORGULLO, 0, "Épica. Catorce estrofas. Empieza con un dragón."],
			[M, SORPRESA, DEDO, "Aquí nunca ha entrado un dragón."],
			[C, PIENSA, 0, "Por eso se ha quedado en una estrofa."],
			[C, RUBOR, 0, "La verdad es que llevo tres noches. Me salen batallas, tormentas… y nada que suene a aquí."],
			[M, NORMAL, DEDO, "¿Y a qué suena aquí?"],
			[C, SORPRESA, 0, "Oye, las preguntas bonitas las hago yo."],
			[M, ALEGRE, DEDO, "Calla un momento. Escucha."],
			[N, 0, 0, "Se callan. El caldero grande, al enfriarse, hace «cloc». Muy de vez en cuando."],
			[N, 0, 0, "Una tabla cruje. En el huerto, alguien ronca: el duende."],
			[C, SORPRESA, 1, "¡Ese «cloc» va a compás!"],
			[M, ALEGRE, POCION, "Lo hace todas las noches. Yo ya no me duermo sin él."],
			[C, ALEGRE, 0, "Cloc… dos, tres, cloc. ¡Es un vals! ¡Tienes un caldero que toca valses!"],
			[N, 0, 0, "Laúdez toca bajito. Cuatro notas, y espera al caldero. Cuatro notas, y espera."],
			[C, PIENSA, 0, "«Al fondo de la villa hay un caldero…» ¿Y qué rima con caldero?"],
			[M, PIENSA, LIBRO, "Tendero. Sombrero. Dinero."],
			[C, SORPRESA, 1, "¿Dinero? ¿En una canción mía? Antes vuelvo al dragón."],
			[C, NORMAL, 2, "A ver, dime. Cuando alguien abre esa puerta, ¿qué es lo primero que piensas?", [
				["«Por fin has venido»", [
					[M, RUBOR, DEDO, "«Por fin». Aunque no lo conozca de nada. Como si llevara un rato esperándolo."],
					[C, SORPRESA, 0, "Esperándolo… Te espero. ¡Caldero, te espero!"]]],
				["«A ver si cierro ya»", [
					[M, RUBOR, DEDO, "«A ver si cierro ya». Y luego se van, y me quedo un rato mirando la puerta."],
					[C, ALEGRE, 0, "O sea, que esperas. ¡Te espero! ¡Caldero, te espero!"]]]]],
			[C, ORGULLO, 1, "«Al fondo de la villa hay un caldero. Si vienes tarde, da igual: te espero»."],
			[N, 0, 0, "El caldero hace «cloc» justo al final. Los dos juran que ha sido a propósito."],
			[M, RUBOR, LIBRO, "Es… es muy bonita, Laúdez."],
			[C, PIENSA, 0, "Qué raro. Con esa nota ha vibrado algo dentro del laúd. Como papel."],
			[N, 0, 0, "Mete dos dedos por la boca del laúd y saca una hoja doblada muchas veces."],
			[C, SORPRESA, 2, "El laúd era de mi maestro. Con lo que llevara dentro. Nunca había mirado."],
			[C, NORMAL, 2, "Contaba que la primera dueña le pagó una vez con una hoja de su libro. Por una nana."],
			[PAGINA],
			[C, SORPRESA, 2, "Caldero. Te espero. ¡Llevo toda la vida tocando con eso dentro!"],
			[REACCION],
			[C, PIENSA, 0, "Entonces la canción no es mía del todo."],
			[M, NORMAL, DEDO, "Es tuya, y de tu maestro, y de quien la escribió. Tócala otra vez."],
			[C, ORGULLO, 1, "La partitura se queda aquí. Con los «cloc» apuntados, para que nadie se los salte."],
			[C, ALEGRE, 0, "Desde el principio. Cuando quiera el caldero."],
			[N, 0, 0, "Cloc."],
		],
	},
	# Nyx: 0 de brazos cruzados, 1 con la carta, 2 con la mano en la cadera.
	&"npc_elfo_oscuro": {
		"titulo": "Sesenta años y una carta", "lugar": "El tejado del emporio, con luna",
		"fondo": "tejado", "musica": &"luna", "rep": 8000, "recuerdo": &"deco_farol_tejado",
		"queda": ["Fue el domingo, a plena luz y con sombrero. Repitió dos veces.",
			"Fue el domingo, con sombrero. Su madre ya sabe quién es la maga que se come las cartas."],
		"pagina": ["Para las cartas difíciles", "Se escribe entera.\nSe deja enfriar una noche.\nY se manda, aunque haya salido torpe.\n\n(Yo nunca paso del segundo punto.)"],
		"guion": [
			[N, 0, 0, "Hay un farol encendido en el tejado. La maga sube con dos tazas y cuidado con las tejas."],
			[M, ALEGRE, POCION, "Sabía que eras tú. Los gatos no traen farol."],
			[C, NORMAL, 0, "Los gatos tampoco hacen preguntas."],
			[M, NORMAL, DEDO, "No te he preguntado nada."],
			[C, PIENSA, 0, "Ibas a hacerlo. Se te pone cara."],
			[N, 0, 0, "La maga se sienta. Una teja resbala, cae al huerto y alguien protesta en idioma duende."],
			[C, NORMAL, 1, "Me han contestado. Mi familia."],
			[M, SORPRESA, DEDO, "¡Nyx! ¡Después de sesenta años! ¿Y qué dicen?"],
			[C, PIENSA, 1, "No lo sé. Llegó hace cuatro días."],
			[M, SORPRESA, DEDO, "¿Llevas cuatro días con ella en la mano?"],
			[C, RUBOR, 1, "No seas ridícula. También la he tenido en el bolsillo."],
			[C, NORMAL, 1, "Cerrada, todavía puede decir cualquier cosa. Abierta, solo dirá una."],
			[M, PIENSA, LIBRO, "¿Y qué crees que dice?"],
			[C, PIENSA, 0, "Que mi madre me guardó el sitio en la mesa. Y que un día se cansó."],
			[C, NORMAL, 0, "Me fui por una discusión. Ya no sé cuál. Solo recuerdo lo bien que cerré la puerta."],
			[M, RUBOR, LIBRO, "…Ya. Lo de la puerta lo entiendo."],
			[C, SORPRESA, 2, "¿Tú?"],
			[M, NORMAL, DEDO, "Otro día. Hoy te toca a ti."],
			[C, PIENSA, 1, "Pues decide, que se me enfría la infusión. ¿Cómo lo hacemos?", [
				["Ábrela tú, yo me quedo", [
					[M, NORMAL, POCION, "Ábrela tú. Yo miro la luna y no me muevo de aquí."],
					[N, 0, 0, "Nyx rompe el lacre con la uña. Tarda lo suyo: es una uña muy cuidada."]]],
				["Dame, la leo yo", [
					[M, ORGULLO, DEDO, "Dame. La leo yo primero y, si es mala, me la como."],
					[C, ALEGRE, 0, "Te la comerías de verdad."],
					[N, 0, 0, "La maga la abre, la mira y se la devuelve sin decir nada, con los ojos muy brillantes."]]]]],
			[C, SORPRESA, 1, "Es la letra de mi madre."],
			[C, PIENSA, 1, "«Setas negras, una cebolla, sal gorda. Fuego bajo. No tengas prisa»."],
			[M, PIENSA, DEDO, "¿Es una receta?"],
			[C, RUBOR, 1, "El estofado de los domingos. Mi favorito."],
			[C, NORMAL, 1, "Y debajo: «Es para seis. Somos cinco»."],
			[N, 0, 0, "Durante un rato no habla nadie. La luna, que es muy discreta, se tapa con una nube."],
			[C, RUBOR, 0, "Se me ha metido algo en el ojo. Una teja."],
			[M, ALEGRE, POCION, "Enorme, la teja. Toma, bebe."],
			[C, ORGULLO, 2, "Iré el domingo. De día, si hace falta. Con el sombrero."],
			[C, PIENSA, 2, "Esto del tejado no fue idea mía. Aquí subía la primera dueña. Con dos tazas, como tú."],
			[M, SORPRESA, DEDO, "¿La conociste?"],
			[C, NORMAL, 0, "Los elfos tenemos tiempo de conocer a todo el mundo. Me dio una hoja: «Para cuando escribas»."],
			[C, NORMAL, 1, "Supongo que ya he escrito."],
			[PAGINA], [REACCION],
			[C, NORMAL, 0, "Quédate el farol. Ya no necesito que se vea que estoy aquí."],
			[M, ALEGRE, DEDO, "¿Y si un día lo enciendo yo?"],
			[C, ALEGRE, 2, "Entonces subiré. Tú trae las tazas."],
		],
	},
}

## Todos, por la reputación a la que se abren.
static var E: Dictionary = _juntar()

## Lo que dice al ver la primera hoja, la segunda, la tercera… (la última vale para el resto).
const HOJAS: Array = [
	[
		[M, SORPRESA, LIBRO, "Esta letra… Las erres con rabito."],
		[M, PIENSA, LIBRO, "Es una hoja del libro grande. Del que le faltan páginas."],
		[N, 0, 0, "La maga la dobla con mucho cuidado. Tarda un poco más de la cuenta en levantar la vista."],
		[M, RUBOR, DEDO, "No es nada. Gracias por guardarla."],
	],
	[
		[M, SORPRESA, LIBRO, "Otra hoja. Y las mismas erres con rabito."],
		[M, PIENSA, LIBRO, "Te lo cuento a ti, que si no, no se lo cuento a nadie. Es la letra de mi abuela."],
		[M, NORMAL, LIBRO, "La primera dueña era mi abuela. Y yo me fui de aquí dando un portazo."],
		[M, RUBOR, LIBRO, "Cuando quise volver, ya no había nadie detrás del mostrador."],
		[N, 0, 0, "No hace falta contestar nada. Se queda a su lado, que es mejor."],
	],
	[
		[M, SORPRESA, LIBRO, "Tres hojas. Tres personas que casi ni se conocen."],
		[M, PIENSA, LIBRO, "No se le perdieron. Mi abuela las fue repartiendo, una a una."],
		[M, RUBOR, LIBRO, "Para que tuviera que hablar con la gente si quería juntar el libro. Será posible."],
		[N, 0, 0, "Se ríe. Luego se seca los ojos con la manga, que para eso es tan ancha."],
		[M, ORGULLO, LIBRO, "Pues muy bien, abuela. Voy a encontrarlas todas."],
	],
]


static func _juntar() -> Dictionary:
	var todos: Dictionary = {}
	for d in [CON_HOJA, EpisodiosVecinos.E, EpisodiosCaminos.E, EpisodiosNoche.E, EpisodiosCorte.E]:
		todos.merge(d)
	var orden: Array = todos.keys()
	orden.sort_custom(func(a, b): return todos[a].rep < todos[b].rep or (todos[a].rep == todos[b].rep and String(a) < String(b)))
	var out: Dictionary = {}
	for k in orden:
		out[k] = todos[k]
	return out


static func hay(skin: StringName) -> bool:
	return E.has(skin)


## Las frases en orden, con las de la hoja número `hoja` en su sitio.
static func guion(skin: StringName, hoja: int) -> Array:
	var out: Array = []
	for f in E[skin].guion:
		if f[0] == REACCION:
			out.append_array(HOJAS[clampi(hoja, 1, HOJAS.size()) - 1])
		else:
			out.append(f)
	return out
