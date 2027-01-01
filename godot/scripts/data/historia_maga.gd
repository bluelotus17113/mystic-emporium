class_name HistoriaMaga
extends Object
## La historia de la maga, en seis capítulos y por orden. Cada uno se abre con algo que ya
## se hace jugando. Quien los pone en escena es EpisodioMaga; quien los apunta, AlbumManager.
##
## Las frases van como en Episodios, y además:
## [ENTRA, skin, nombre] quién está a la derecha ("" = nadie); [FONDO, cuál, con_maga?];
## [SUENA, sonido]; [PAGINA, número de `paginas`]; [SI_ESTRELLA, sin hacer, ya hecha].
## A quien juega nunca se le pone género.

const ENTRA := &"entra"
const FONDO := &"fondo"
const SUENA := &"suena"
const SI_ESTRELLA := &"si_estrella"

const M := Episodios.M
const C := Episodios.C
const N := Episodios.N
const SI := Episodios.SI
const PAGINA := Episodios.PAGINA
const NORMAL := Bocadillo.NORMAL
const ALEGRE := Bocadillo.ALEGRE
const SORPRESA := Bocadillo.SORPRESA
const PIENSA := Bocadillo.PIENSA
const ORGULLO := Bocadillo.ORGULLO
const RUBOR := Bocadillo.RUBOR
const DEDO := Episodios.DEDO
const LIBRO := Episodios.LIBRO
const POCION := Episodios.POCION

const REP: int = 600       ## para el primero
const ABUELA := &"maga_abuela"       ## 0 en jarras, 1 con la cuchara, 2 con el librote
const ANSELMO := &"npc_anciano_sabio"   ## 0 brazos cruzados, 1 con la carta, 2 con el tarro

const CAPITULOS: Array[Dictionary] = [
	{
		"titulo": "La llave", "lugar": "El desván, un domingo de lluvia",
		"fondo": "desvan", "musica": &"abuela", "recuerdo": &"deco_sombrero_nina",
		"falta": "Cuando la tienda sea un poco más conocida: 600 de reputación.",
		"queda": ["El sombrero ya le queda pequeño. En la viga hay una raya nueva: la tuya.",
			"El sombrero era de una niña que se creía muy mayor. En la viga hay una raya nueva: la tuya."],
		"guion": [
			[N, 0, 0, "Domingo. Llueve. No entra nadie, y el caldero hace «cloc» por hacer algo."],
			[M, NORMAL, DEDO, "¿Tienes un rato? Quería enseñarte el desván. Es que subir sola me da… polvo."],
			[N, 0, 0, "La trampilla cruje. La maga dice «perdón», y no está claro a quién."],
			[M, PIENSA, DEDO, "Cuidado con la viga, que está baja. Todo el mundo se da una vez. Yo me di cuatro mil."],
			[N, 0, 0, "Hay una cama pequeña, hecha. Una colcha de retales. Ni una mota de polvo encima."],
			[M, RUBOR, DEDO, "Vale. La limpio yo. Los jueves, cuando crees que estoy contando frascos."],
			[M, NORMAL, LIBRO, "Aquí dormía yo. Desde esa ventana se oye la fuente, cuando hay fuente."],
			[N, 0, 0, "De la percha cuelga un sombrero de maga, muy chico. Le falta un trozo del ala."],
			[M, ORGULLO, DEDO, "Eso fue una cabra. Duquesa. Le dije que no era comida y me miró como si no supiera yo nada."],
			[M, NORMAL, DEDO, "Es de cuando tenía siete años. A ver, sujétamelo.", [
				["«Te quedaría pequeño»", [
					[M, ALEGRE, DEDO, "Ahora sí. Con siete años me tapaba los ojos."],
					[M, RUBOR, DEDO, "Iba por la villa chocándome con las cosas. Muy digna, eso sí."]]],
				["«¿De quién era?»", [
					[M, ALEGRE, DEDO, "De una niña que se creía muy mayor."],
					[M, RUBOR, DEDO, "A los siete ya firmaba «Maga». Con una erre, porque me gustaba más. «Marga»."]]]]],
			[N, 0, 0, "Se lo prueba. Se le queda en lo alto de la cabeza, como un dedal. No se lo quita."],
			[M, PIENSA, DEDO, "Y esto es la viga de las alturas. Una raya cada cumpleaños. Cuatro, cinco, seis…"],
			[M, ALEGRE, DEDO, "Aquí hice trampa. Me puse de puntillas. Mira, lo pone al lado: «de puntillas»."],
			[N, 0, 0, "Las rayas suben a lápiz, hasta los catorce. Por encima hay tres más. Son de otro color."],
			[M, SORPRESA, LIBRO, "Esas no las había visto."],
			[M, PIENSA, LIBRO, "Quince. Dieciséis. Diecisiete… Yo a los quince ya no vivía aquí."],
			[N, 0, 0, "Al lado de la última hay un interrogante, y una nota: «a los diecisiete ya no se crece»."],
			[M, RUBOR, LIBRO, "Las puso a ojo. Cada año, el día de mi cumpleaños. Se ponía aquí y calculaba."],
			[N, 0, 0, "No dice quién. Se quita las botas, se pone contra la viga y se queda muy recta."],
			[M, NORMAL, DEDO, "¿Qué? ¿Por dónde voy?"],
			[N, 0, 0, "Un dedo por debajo de la última raya. Solo uno."],
			[M, ALEGRE, DEDO, "Se equivocó de un dedo. En tres años."],
			[M, RUBOR, DEDO, "Siempre me hacía más alta de lo que era."],
			[N, 0, 0, "Llueve más fuerte. La maga se saca un cordón del cuello. Cuelga una llave, muy gastada."],
			[M, PIENSA, DEDO, "Es la de abajo, la de la puerta. Me la llevé cuando me fui. No sé ni por qué."],
			[M, NORMAL, DEDO, "La he tocado tanto que ya no abriría nada. Mira, casi no le quedan dientes."],
			[M, PIENSA, LIBRO, "El día que volví la traía en la mano. Había ensayado una cosa que decir y todo."],
			[M, RUBOR, LIBRO, "Y no me hizo falta. La puerta no estaba cerrada. Empujé, y ya."],
			[N, 0, 0, "Abajo, el caldero hace «cloc». Parece que pregunta si vais a tardar mucho."],
			[M, ORGULLO, DEDO, "¡Que ya vamos! Pero antes ponte tú. Ahí, contra la viga. Sin puntillas, que lo apunto."],
			[N, 0, 0, "Te pone un libro en la cabeza y raya la madera. Escribe algo al lado, tapándolo con la mano."],
			[N, 0, 0, "«Quien se quedó.»"],
			[M, ALEGRE, DEDO, "El sombrero te lo bajas tú, que en la tienda hará gracia. Y si viene una cabra, escóndelo."],
		],
	},
	{
		"titulo": "La fuente", "lugar": "La plaza, al anochecer",
		"fondo": "plaza", "musica": &"abuela", "recuerdo": &"deco_tarro_deseos",
		"falta": "Cuando vuelvan la fuente y la casa del tejado morado.",
		"queda": ["La última moneda la tiró ella. No pidió nada: dio las gracias.",
			"La última moneda se quedó en el tarro. Ese deseo ya se había cumplido."],
		"guion": [
			[N, 0, 0, "La fuente lleva unos días corriendo. La maga ha bajado a oírla «solo un minuto». Hace una hora."],
			[M, PIENSA, DEDO, "Suena igual. Creía que me acordaba mal, y no. Hace «glu» cada siete «chas»."],
			[ENTRA, ANSELMO, "Don Anselmo"],
			[C, NORMAL, 0, "Cada ocho. Siempre has contado deprisa."],
			[M, SORPRESA, DEDO, "¡Don Anselmo! ¿Cómo que siempre?"],
			[C, NORMAL, 0, "Treinta años de maestro en esta villa. Las erres con rabito no las enseño yo."],
			[C, PIENSA, 0, "He visto tus etiquetas. Solo dos personas han hecho esa erre. Y una eras tú, en la segunda fila."],
			[M, RUBOR, DEDO, "…Hola, maestro."],
			[C, ORGULLO, 0, "La mesa sigue en el techo, por si te interesa."],
			[M, SORPRESA, LIBRO, "¿¡No la ha bajado!?"],
			[C, NORMAL, 0, "No he podido. Dije en la escuela que era para colgar los abrigos."],
			[M, RUBOR, LIBRO, "¿Y desde cuándo sabe que soy yo?"],
			[C, ALEGRE, 0, "Desde la primera infusión. Me la diste con dos de azúcar sin preguntar."],
			[C, PIENSA, 0, "Me hice el despistado. Pensé que lo dirías cuando quisieras. Pero soy viejo, y hoy hay fuente."],
			[N, 0, 0, "Don Anselmo deja un tarro en el borde. Pesa. Está lleno de monedas hasta la mitad."],
			[C, NORMAL, 2, "Cuando la fuente se secó, bajé a barrerla. Estaban todas en el fondo. Me las llevé para contarlas."],
			[C, NORMAL, 2, "Un maestro cuenta las cosas, qué quieres. Mil noventa y cinco."],
			[M, PIENSA, DEDO, "Es mucho deseo para una villa tan chica."],
			[C, PIENSA, 2, "Es uno solo. Míralas bien."],
			[N, 0, 0, "Todas tienen la misma muesca en el canto. La maga pasa el dedo por una. Y por otra."],
			[M, SORPRESA, LIBRO, "Esto lo hace el cajón del mostrador. El nuestro. Muerde las monedas al cerrarse."],
			[C, NORMAL, 2, "Bajaba cada mañana, antes de abrir. Una moneda. Con nieve también. Con fiebre, una vez, también."],
			[C, PIENSA, 2, "Le pregunté qué pedía. «Si se cuenta, no se cumple», me dijo. Y me llamó cotilla."],
			[M, RUBOR, LIBRO, "Mil noventa y cinco mañanas. Son tres años."],
			[C, NORMAL, 0, "Tres justos. Desde el día después de que dejaras tú la escuela."],
			[N, 0, 0, "La fuente hace «glu». Nadie cuenta los «chas»."],
			[C, PIENSA, 0, "Te diré otra cosa. En esos tres años no la oí dar un portazo."],
			[C, NORMAL, 0, "Cerraba las puertas con las dos manos, muy despacio. Como si pudiera asustar a alguien."],
			[M, RUBOR, DEDO, "…"],
			[N, 0, 0, "La maga busca algo en la manga. Un pañuelo no: una moneda. Tiene la muesca. Es de hoy."],
			[M, PIENSA, DEDO, "La cogí del cajón al salir, sin pensar. ¿Qué hago con ella?", [
				["Que la tire la maga", [
					[N, 0, 0, "Se pone de espaldas, como hay que ponerse, y la tira por encima del hombro. Da en el borde. Entra."],
					[C, ALEGRE, 0, "¿Qué has pedido?"],
					[M, ALEGRE, DEDO, "Nada. He dado las gracias. Que nadie las da nunca, pobre fuente."]]],
				["Guardarla en el tarro", [
					[N, 0, 0, "Cae encima de las otras y suena igual que ellas. Mil noventa y seis."],
					[C, NORMAL, 2, "¿Y el deseo?"],
					[M, ALEGRE, DEDO, "Este ya se ha cumplido, me parece. Solo que llegó un poco tarde a verlo."]]]]],
			[C, NORMAL, 2, "El tarro es vuestro. Yo ya las he contado bastante."],
			[C, ORGULLO, 0, "Y pásate por la escuela. A ver si entre los dos bajamos la mesa."],
			[M, RUBOR, DEDO, "Es que no sé bajarla, maestro. Solo sé subirla."],
			[N, 0, 0, "Don Anselmo se ríe hasta que le da la tos. Luego se queda un rato a oír la fuente. Cada ocho."],
		],
	},
	{
		"titulo": "El libro", "lugar": "El mostrador, una noche sin sueño",
		"fondo": "tienda", "musica": &"abuela", "recuerdo": &"deco_campanilla",
		"falta": "Cuando hayas oído a dos clientes que guardaban una hoja del libro.",
		"queda": ["Te lo contó entero, con los tres calderos. La campanilla suena ronca.",
			"Te contó lo que quiso, que fue todo. La campanilla suena ronca."],
		"paginas": [["En el plato de la campanilla", "No arreglar.\nYa la arreglará ella\ncuando vuelva."]],
		"guion": [
			[N, 0, 0, "Son las tres de la mañana y hay luz en el mostrador. La maga está recolocando los frascos por color."],
			[M, SORPRESA, POCION, "¡Ay! ¿Te he despertado? Es que el verde estaba al lado del otro verde."],
			[N, 0, 0, "Junto a ella, el libro grande. Entre las tapas asoman las dos hojas, todavía sueltas."],
			[M, PIENSA, LIBRO, "No las he cosido. Cada vez que cojo la aguja me acuerdo de por qué faltan."],
			[M, NORMAL, LIBRO, "Te dije que me fui dando un portazo. No te dije por qué.", [
				["«Cuéntamela entera»", [
					[M, ORGULLO, LIBRO, "¿Entera? Entonces siéntate, que tiene calderos."]]],
				["«Solo si quieres contarla»", [
					[M, RUBOR, LIBRO, "Quiero. Es que nunca me lo habían preguntado así. Siéntate, anda."]]]]],
			[M, PIENSA, LIBRO, "Tenía catorce años y lo sabía todo. Y quería hacer la Estrella."],
			[FONDO, "tienda_antes", false],
			[N, 0, 0, "La misma tienda, con sol. El mostrador recién fregado. Huele a pan y a algo morado."],
			[ENTRA, ABUELA, "La abuela"],
			[C, NORMAL, 1, "Ese caldero no, que es el de las sopas."],
			[N, 0, 0, "—Es que es el grande —dice la niña. Lleva el sombrero torcido y la última página en la mano."],
			[C, SORPRESA, 0, "¿De dónde has sacado eso?"],
			[N, 0, 0, "—Del libro. Ya sé hacerlo todo, abuela. Solo me falta la Estrella. Puedo hacerla hoy."],
			[C, PIENSA, 2, "No. Esa receta no sale sola."],
			[N, 0, 0, "Seis palabras, contando el no. La niña las oyó todas, y entendió otra cosa."],
			[N, 0, 0, "Esperó a que fuera la hora de la siesta. Y lo intentó."],
			[SUENA, &"torreta_rota"],
			[N, 0, 0, "Se rompieron tres calderos y la ventana. El de las sopas salió a la calle y no paró hasta la fuente."],
			[C, SORPRESA, 0, "¿Estás bien? ¿Te has hecho daño? ¡Las manos, enséñame las manos!"],
			[N, 0, 0, "—¡Lo sabías! ¡Sabías que yo no podía!"],
			[C, PIENSA, 0, "No he dicho eso. He dicho que no sale…"],
			[N, 0, 0, "No la dejó acabar. Cogió la llave, la capa y medio queso."],
			[SUENA, &"maga_portazo"],
			[N, 0, 0, "Fue un portazo muy bueno. La campanilla se cayó y se partió en dos."],
			[C, RUBOR, 0, "…"],
			[ENTRA, &"", ""],
			[FONDO, "tienda", true],
			[M, RUBOR, LIBRO, "Y ya está. Eso es todo. Me fui por seis palabras y ni siquiera las oí bien."],
			[M, NORMAL, POCION, "El queso me duró dos días. El enfado, bastante más."],
			[M, PIENSA, LIBRO, "Pensaba volver cuando me saliera algo grande. Para que lo viera. Siempre faltaba un poco."],
			[N, 0, 0, "No dices nada. Te agachas a mirar debajo del mostrador, donde guardáis los platos que nadie usa."],
			[N, 0, 0, "Al fondo hay uno tapado con un paño. Dentro, dos trozos de bronce. Y un papel."],
			[PAGINA, 0],
			[M, SORPRESA, LIBRO, "Es… la campanilla."],
			[N, 0, 0, "La maga lee el papel otra vez. Y otra. Son tres líneas, pero se ve que dan para mucho."],
			[M, RUBOR, DEDO, "Estaba tan segura. «Cuando vuelva.» No «si vuelve»."],
			[M, ORGULLO, DEDO, "Trae la cola de duende. Tú sujetas ese lado y yo este. Sin reírse, que tiembla."],
			[N, 0, 0, "Tardáis un buen rato. Os quedáis con un dedo pegado cada uno. El caldero hace «cloc», de público."],
			[SUENA, &"maga_campanilla"],
			[N, 0, 0, "Suena ronca. Como si se acabara de levantar."],
			[M, ALEGRE, DEDO, "Está perfecta."],
			[N, 0, 0, "Luego enhebra la aguja y cose las hojas en su sitio. Duerme hasta las once."],
		],
	},
	{
		"titulo": "Las páginas", "lugar": "El emporio, un domingo, con las sillas juntas",
		"fondo": "tienda_antes", "musica": &"maga", "recuerdo": &"deco_cuadro_villa",
		"falta": "Cuando tengáis las tres hojas del libro.",
		"queda": ["Encajaban por los bordes rotos. Por detrás estaba la villa entera.",
			"Encajaban a contraluz. Por detrás estaba la villa entera."],
		"paginas": [["", "«Cuando estén todas las luces,\nsube a la academia.»"]],
		"guion": [
			[N, 0, 0, "Domingo por la tarde. La maga ha puesto todas las sillas en corro y ha hecho una tarta. Más o menos."],
			[M, NORMAL, DEDO, "Les he dicho que era para merendar. Es para merendar. Y para otra cosa."],
			[ENTRA, &"npc_aldeano", "Tomás"],
			[C, ALEGRE, 0, "¡Buenas! Traigo nabos. Por si la tarta… Bueno. Traigo nabos."],
			[ENTRA, &"npc_bardo", "Laúdez"],
			[C, ORGULLO, 1, "¡He compuesto algo para la ocasión! No sé cuál es la ocasión. Por eso tiene tantas estrofas."],
			[ENTRA, &"npc_elfo_oscuro", "Nyx"],
			[C, NORMAL, 0, "He entrado por la puerta. Que conste. Me ha costado."],
			[N, 0, 0, "Se sientan. Se miran los zapatos. Se han cruzado mil veces en la cola y no saben qué decirse."],
			[M, RUBOR, LIBRO, "A ver. Cada uno me guardasteis una hoja. Años. Sin saber lo de los demás."],
			[M, NORMAL, LIBRO, "Las escribió mi abuela. Y yo quería que supierais de quién era la letra."],
			[C, PIENSA, 2, "La de las dos tazas. Me lo figuraba. Subes la escalera haciendo el mismo ruido."],
			[ENTRA, &"npc_aldeano", "Tomás"],
			[C, RUBOR, 0, "A mí me la dio cuando nació Inés. Me dijo: «A ti te va a tocar esperar. Esto ayuda»."],
			[ENTRA, &"npc_bardo", "Laúdez"],
			[C, NORMAL, 2, "Con la nana me durmieron a mí. No se lo digáis a nadie. O sí. Hace una estrofa bonita."],
			[N, 0, 0, "La maga saca las hojas para enseñarlas. Las ha cosido, pero se sueltan con un suspiro. Lo da."],
			[SUENA, &"ui_hover"],
			[N, 0, 0, "Las tres caen al suelo del revés. Por detrás hay rayas de colores. Nadie se había fijado."],
			[C, SORPRESA, 1, "¡La mía tiene media casa!"],
			[ENTRA, &"npc_aldeano", "Tomás"],
			[C, SORPRESA, 0, "¡La mía, la otra media!"],
			[M, SORPRESA, LIBRO, "Esperad. Esperad, esperad. Van juntas. ¿Cómo van?", [
				["Por los bordes rotos", [
					[N, 0, 0, "Un pico con un hueco, un hueco con un pico. Las arrancó a mano, y aposta. Encajan."],
					[M, ORGULLO, LIBRO, "Ni un roto al azar. Será posible, esta mujer."]]],
				["A contraluz", [
					[N, 0, 0, "Tomás sujeta una, Laúdez otra, Nyx la otra. Contra la ventana, los caminos se juntan."],
					[M, ORGULLO, LIBRO, "¡No os mováis! Laúdez, no respires. Así."]]]]],
			[PAGINA, 0],
			[N, 0, 0, "Es la villa, vista desde arriba. Con todas las casas. Y en todas las casas, la ventana encendida."],
			[M, PIENSA, LIBRO, "Cuando lo dibujó ya se estaban yendo todos. Ya no estaba así."],
			[ENTRA, &"npc_elfo_oscuro", "Nyx"],
			[C, PIENSA, 2, "No dibujó lo que veía. Yo miro tejados, sé distinguirlo. Dibujó lo que faltaba."],
			[M, RUBOR, LIBRO, "«Cuando estén todas las luces.» Y para juntar el papel tenía que juntaros a vosotros."],
			[M, ALEGRE, DEDO, "Me ha puesto deberes. Lleva años sin estar y me ha puesto deberes."],
			[ENTRA, &"npc_bardo", "Laúdez"],
			[C, ORGULLO, 1, "¡Ya sé cuál es la ocasión! Me sobran nueve estrofas. Empiezo por la décima."],
			[N, 0, 0, "Canta. Tomás da palmas donde no es. Nyx dice que se va, y coge otro trozo de tarta."],
			[ENTRA, &"", ""],
			[N, 0, 0, "Se hace de noche y nadie mira la hora. Cuando por fin se marchan, se van los tres juntos."],
			[M, NORMAL, LIBRO, "Voy a enmarcarlo. Y a coser las hojas del derecho, que también las quiero."],
			[M, ALEGRE, DEDO, "¿Te has fijado? Han repetido tarta. Nadie repite mi tarta."],
			[N, 0, 0, "El caldero hace «cloc». La maga le da un trozo también."],
		],
	},
	{
		"titulo": "La carta", "lugar": "La escalinata de la academia, con todas las luces",
		"fondo": "academia", "musica": &"estrella", "recuerdo": &"deco_carta",
		"falta": "Cuando la villa entera vuelva a tener luz.",
		"queda": ["Le dijiste que la abriera, y la abrió. Abajo estaban todas las luces.",
			"Esperasteis lo que hizo falta. Abajo estaban todas las luces."],
		"paginas": [
			["Querida niña:", "Esta carta la he empezado\nmil noventa y cinco veces.\nNunca paso del segundo punto.\nA ver hoy."],
			["Primer punto", "Perdona.\n\nTe lo dije mal. Y luego no supe\ndecírtelo mejor."],
			["Segundo punto", "«No sale sola» no era que tú no pudieras.\nEra que no se puede hacer a solas.\nHacen falta dos.\n\nYo sola tampoco pude. Por eso."],
			["Tercer punto", "La puerta no la cierro con llave.\nNi hoy ni ningún día.\nAsí no tendrás que llamar.\n\nTu abuela"],
		],
		"guion": [
			[N, 0, 0, "La maga sube la escalinata de dos en dos. A la mitad se acuerda de que no está en forma."],
			[M, PIENSA, DEDO, "Un… momento. Son… muchos… escalones. No os riáis, farolas."],
			[N, 0, 0, "Arriba se da la vuelta. Y se le olvida que estaba cansada."],
			[M, SORPRESA, DEDO, "Están todas."],
			[M, NORMAL, LIBRO, "La fuente. El mercado. La seta. La torre… Es el dibujo. Estamos dentro del dibujo."],
			[ENTRA, ANSELMO, "Don Anselmo"],
			[C, NORMAL, 0, "Ochenta y cuatro escalones. Los contaba con los de tu curso."],
			[M, SORPRESA, DEDO, "¡Maestro! ¿Ha subido usted solo hasta aquí?"],
			[C, ORGULLO, 0, "He salido después de comer. Se ve venir, lo de las luces. Casa a casa."],
			[C, PIENSA, 1, "Me dio esto para ti. Con instrucciones. Era muy de dar instrucciones."],
			[C, NORMAL, 1, "«Cuando estén todas las luces. Ni una menos. Si falta la del mercado, te esperas.»"],
			[N, 0, 0, "Es un sobre. El lacre tiene una luna. La maga lo coge con las dos manos, como si quemara."],
			[M, RUBOR, LIBRO, "¿Usted sabe lo que pone?"],
			[C, NORMAL, 0, "Sé lo que le costó. Venía a mi casa a por papel. Me dejó sin papel dos inviernos."],
			[C, NORMAL, 0, "Os espero abajo. Despacio. Son ochenta y cuatro también de bajada."],
			[ENTRA, &"", ""],
			[N, 0, 0, "Os sentáis en el último escalón. El sobre se queda un rato en el regazo de la maga."],
			[M, PIENSA, LIBRO, "¿Y si está enfadada? Hace años de esto y sigo pensando: ¿y si está enfadada?", [
				["«Ábrela»", [
					[M, RUBOR, LIBRO, "Vale. Ya. A la de tres. Una, dos…"],
					[N, 0, 0, "La abre en el dos."]]],
				["«Cuando tú quieras»", [
					[N, 0, 0, "Pasa un rato. Se oye la fuente, allá abajo. Siete, ocho, «glu»."],
					[M, RUBOR, LIBRO, "Cada ocho. Tenía razón el maestro. …Ya quiero."]]]]],
			[PAGINA, 0],
			[PAGINA, 1],
			[N, 0, 0, "La maga baja la hoja. Respira. La vuelve a subir."],
			[PAGINA, 2],
			[M, SORPRESA, LIBRO, "Hacen falta dos."],
			[M, RUBOR, LIBRO, "«No sale sola.» No era yo. Era la receta. ¡La receta no sale sola!"],
			[N, 0, 0, "Se ríe y llora a la vez, que es dificilísimo y hace un ruido rarísimo."],
			[PAGINA, 3],
			[M, RUBOR, LIBRO, "La puerta. Por eso estaba abierta."],
			[M, PIENSA, LIBRO, "Todos estos años con la llave al cuello. Y nunca hizo falta ninguna llave."],
			[N, 0, 0, "Abajo brillan las ventanas. Desde aquí, la de la tienda es una más. Tú sabes cuál es."],
			[M, NORMAL, DEDO, "Dos. Ella me lo quería decir a mí. Y yo no tenía con quién, así que no lo entendía."],
			[SI_ESTRELLA, [
				[M, ORGULLO, DEDO, "Pues ahora tengo. Cuando la hagamos, la hacemos a medias. Un ingrediente cada vez."],
				[M, ALEGRE, DEDO, "Y si explota, explota a medias también."]],
			[
				[M, SORPRESA, DEDO, "Espera. Nuestra Estrella. Tú echabas las cosas y yo removía. ¡La hicimos entre dos!"],
				[M, ALEGRE, DEDO, "¡Y ni nos dimos cuenta! Ay, abuela. Lo que te habrías reído."]]],
			[N, 0, 0, "Se guarda la carta debajo del lazo, donde antes llevaba la llave."],
			[M, NORMAL, DEDO, "¿Bajamos? Que el maestro irá por el escalón doce."],
			[N, 0, 0, "Iba por el nueve."],
		],
	},
	{
		"titulo": "La Estrella", "lugar": "El emporio, la noche de la Estrella",
		"fondo": "tienda", "musica": &"estrella", "recuerdo": &"deco_retrato",
		"falta": "Cuando brille la Estrella del Emporio.",
		"queda": ["La colgasteis a la vez. Desde entonces, la villa no se apaga.",
			"Dijo que no era suya, que era vuestra. Desde entonces, la villa no se apaga."],
		"paginas": [["Para quien venga detrás", "La puerta está abierta.\nHay una vela, y un caldero\nque hace «cloc».\nSi no sabes, te enseñamos.\n\nEsto no sale solo."]],
		"guion": [
			[N, 0, 0, "Está encima del mostrador, envuelta en un paño de cocina. Brilla a través de los cuadros."],
			[M, RUBOR, DEDO, "No puedo dejar de mirarla. La he tapado para poder hacer la cena y he quemado la cena."],
			[M, PIENSA, LIBRO, "El libro dice que va en el tejado. «Arriba, donde la vea quien esté lejos.»"],
			[ENTRA, &"npc_elfo_oscuro", "Nyx"],
			[C, NORMAL, 2, "El tejado está barrido. He apartado las tejas sueltas. No lo hagáis raro."],
			[ENTRA, &"npc_aldeano", "Tomás"],
			[C, ALEGRE, 0, "He traído la escalera buena. Y a Inés. Y nabos, pero eso es aparte."],
			[ENTRA, &"npc_bardo", "Laúdez"],
			[C, ORGULLO, 0, "Yo no traigo nada. ¡Hoy me callo! Es mi regalo. Disfrutadlo, que no se repite."],
			[ENTRA, ANSELMO, "Don Anselmo"],
			[C, NORMAL, 0, "Yo me quedo abajo, a sujetar la escalera. Ya he subido bastante este año."],
			[ENTRA, &"", ""],
			[FONDO, "tejado", true],
			[N, 0, 0, "Arriba hace fresco. En la calle hay gente mirando. Cada vez más. Alguien ha sacado sillas."],
			[M, PIENSA, DEDO, "De pequeña subía aquí a pedir cosas a las de arriba. Nunca pensé en colgar una."],
			[M, NORMAL, DEDO, "Bueno. ¿Quién la cuelga?", [
				["«A la vez»", [
					[M, ORGULLO, DEDO, "A la vez. Claro. Si ya nos lo habían explicado."]]],
				["«Tú. Es tuya»", [
					[M, NORMAL, DEDO, "No. Es nuestra. Pon la mano aquí."]]]]],
			[N, 0, 0, "Pesa menos de lo que parece. Está tibia, como un pan. A la de tres. Esta vez sí, a la de tres."],
			[SUENA, &"maga_estrella"],
			[FONDO, "estrella", true],
			[N, 0, 0, "Primero se enciende despacio. Luego, del todo. En la calle nadie dice nada. Ni Laúdez."],
			[N, 0, 0, "La luz baja por los tejados y llega a la plaza, al camino, a la nieve de los montes."],
			[M, SORPRESA, DEDO, "Hay alguien."],
			[ENTRA, ABUELA, "La abuela"],
			[N, 0, 0, "Está hecha de la misma luz. Se le ve un poco la chimenea por detrás. Trae la cuchara de madera."],
			[C, NORMAL, 0, "Por fin."],
			[M, RUBOR, DEDO, "Abuela. Yo… Lo del portazo…"],
			[C, ALEGRE, 1, "Menudo portazo. Se oyó en la cordillera. Me preguntaron los ogros."],
			[M, RUBOR, LIBRO, "Entendí otra cosa. Entendí que no podía."],
			[C, PIENSA, 0, "Ya. Y yo me expliqué fatal. Dos brujas con el mismo sombrero y ninguna supo decirlo."],
			[C, NORMAL, 0, "Deja que te vea. De puntillas no, que te conozco."],
			[C, ORGULLO, 0, "Un dedo. Me equivoqué de un dedo."],
			[N, 0, 0, "La maga se ríe con la nariz, muy poco digna. La abuela también. Es la misma risa."],
			[C, NORMAL, 0, "¿Y tú? Eres quien sujetaba el otro lado."],
			[N, 0, 0, "Te mira un rato. Da la impresión de que toma medidas para la viga."],
			[C, ALEGRE, 1, "Me gusta. Quédate con la cuchara grande. A ella no se la des, que remueve al revés."],
			[M, SORPRESA, DEDO, "¡Abuela!"],
			[C, PIENSA, 2, "Una cosa más. Al libro le falta una hoja."],
			[M, PIENSA, LIBRO, "Las tenemos todas. Las cosí yo."],
			[C, NORMAL, 2, "Las mías. Falta la tuya, niña."],
			[N, 0, 0, "La luz se acomoda en la Estrella, como quien se sienta. Donde estaba ella, huele a pan."],
			[ENTRA, &"", ""],
			[M, RUBOR, DEDO, "No se ha despedido."],
			[N, 0, 0, "Encima, la Estrella hace un guiño. Uno solo. Con ese ojo, seguro."],
			[M, ALEGRE, DEDO, "Vale. Sí se ha despedido."],
			[FONDO, "tienda_antes", true],
			[N, 0, 0, "A la mañana siguiente la maga escribe. Tacha mucho. Las erres le salen con rabito."],
			[PAGINA, 0],
			[M, NORMAL, LIBRO, "¿Está bien así? Lo del «cloc» me parecía importante."],
			[SUENA, &"maga_campanilla"],
			[N, 0, 0, "Suena la campanilla, ronca. En la puerta hay alguien con una maleta y cara de no atreverse."],
			[N, 0, 0, "La maga te mira. Se pone recto el sombrero. Se le vuelve a torcer."],
			[M, ALEGRE, DEDO, "¡Pasa, pasa! Está abierto. Por fin has venido."],
		],
	},
]


static func ya_toca(i: int) -> bool:
	match i:
		0: return EndingManager.meta_vista and InventoryManager.reputation >= REP
		1: return VillaManager.esta(&"fuente") and VillaManager.esta(&"cabana")
		2: return hojas() >= 2
		3: return hojas() >= 3
		4: return VillaManager.entera()
		5: return EndingManager.emporium_completed_flag
	return false


static func hojas() -> int:
	return Episodios.CON_HOJA.keys().filter(AlbumManager.visto).size()
