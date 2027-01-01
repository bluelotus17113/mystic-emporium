class_name Ogros
extends Object
## La historia de los ogros: qué se descubre en la isla, qué batalla abre y qué se cuenta
## antes y después. Quien lleva la cuenta es SiegeManager; quien lo pone en escena,
## EpisodioOgros. Las frases, como en Episodios.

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
const DEDO := 0
const LIBRO := 1
const POCION := 2

## `lugar`: el de IslaManager.LUGARES que lo abre; su escena se llama igual. `oleadas`:
## cuántos de cada SiegeManager.VARIANTS. `plano`: lo que se aprende al encontrar el
## lugar; `recuerdo`: lo que se gana con la batalla.
const CAPITULOS: Array = [
	{"lugar": &"huellas", "titulo": "Los que miran", "oleadas": [[3, 0, 0]], "noche": false,
		"despues": &"migas", "monedas": 300, "fama": 8, "plano": &"", "recuerdo": &"",
		"aviso": "Son tres y vienen a curiosear. No dejes que lleguen al huerto."},
	{"lugar": &"tiendas", "titulo": "De noche, para no molestar", "oleadas": [[3, 1, 0], [2, 3, 0], [3, 3, 1]], "noche": true,
		"despues": &"encargo", "monedas": 600, "fama": 15, "plano": &"build_siege_frost_turret", "recuerdo": &"deco_dibujo_migas",
		"aviso": "Las torretas solo tiran a lo que se ve. Alumbra con el ratón."},
	{"lugar": &"tambor", "titulo": "El tambor", "oleadas": [[3, 2, 0], [3, 3, 0], [4, 3, 2]], "noche": false, "niebla": true,
		"lados": [[&"oeste"], [&"norte", &"oeste"], [&"norte", &"sur", &"oeste"]],
		"despues": &"cena", "monedas": 1000, "fama": 22, "plano": &"", "recuerdo": &"deco_tambor",
		"aviso": "Toca el tambor del huerto: abre la niebla y no pueden evitar bailar."},
]

## Migas: 0 manos juntas, 1 con el dibujo, 2 con el bollo. `reta`: la primera respuesta
## empieza la batalla.
const E: Dictionary = {
	&"huellas": {
		"titulo": "Las huellas", "de": "Los ogros, capítulo 1", "lugar": "La cordillera, donde empieza la nieve",
		"fondo": "nieve", "musica": &"dawn", "solo": true, "reta": true,
		"guion": [
			[N, 0, 0, "En la nieve hay una pisada. Dentro de la pisada cabe una bañera."],
			[M, SORPRESA, DEDO, "¡Madre mía! ¿Y esto de quién es?"],
			[N, 0, 0, "Hay otra más allá. Y otras, muy pequeñas, que van a saltitos para no quedarse atrás."],
			[M, PIENSA, LIBRO, "Suben, se paran justo aquí… y se vuelven por donde han venido. Cada noche."],
			[M, PIENSA, DEDO, "¿Qué se verá desde aquí?"],
			[N, 0, 0, "Desde aquí se ve, clarísimo, el tejado del emporio. Con la luz encendida."],
			[M, SORPRESA, DEDO, "¡Nos están mirando la tienda!"],
			[N, 0, 0, "Detrás de ella, una roca estornuda."],
			[M, NORMAL, LIBRO, "Salud."],
			[N, 0, 0, "—Gracias —dice la roca. Y luego, más bajito: —Ay, no."],
			[M, PIENSA, DEDO, "Hay tres ogros detrás de esa piedra. ¿Qué hacemos con ellos?", [
				["Que bajen, si se atreven", [
					[M, ORGULLO, DEDO, "¡Eh, los de la roca! ¡Si tanto os gusta, bajad a verla de cerca!"],
					[N, 0, 0, "Suena un cuerno. Tres pares de botas enormes echan a correr cuesta abajo, muy contentas."],
					[M, SORPRESA, DEDO, "…Van derechos al huerto. ¡Corre!"]]],
				["Hoy no", [
					[M, NORMAL, LIBRO, "Otro día. Llevan tiempo mirando: por esperar un poco más no les va a pasar nada."],
					[N, 0, 0, "La roca suspira, aliviada."]]]]],
		],
	},
	&"migas": {
		"titulo": "Migas", "de": "Los ogros, capítulo 1", "lugar": "El camino del huerto, un rato después",
		"fondo": "camino", "musica": &"dusk",
		"guion": [
			[N, 0, 0, "Dos exploradores ya van monte arriba. El tercero se ha enganchado la bufanda en la valla."],
			[C, SORPRESA, 0, "¡No me comas!"],
			[M, SORPRESA, DEDO, "¿Yo? ¡Pero si el ogro eres tú!"],
			[C, RUBOR, 0, "Ah. Es verdad. Perdón, es que me he puesto nervioso."],
			[M, NORMAL, DEDO, "¿Cómo te llamas?"],
			[C, NORMAL, 0, "Migas. Soy explorador. De los de mirar, no de los de pegar."],
			[M, PIENSA, LIBRO, "¿Y qué miráis tanto?"],
			[C, PIENSA, 0, "Si hay luz. Mi abuela dice que, cuando vuelva a haber luz, hay que bajar."],
			[M, SORPRESA, LIBRO, "¿Bajar? ¿A qué?"],
			[C, ORGULLO, 0, "¡A por lo nuestro!"],
			[C, SORPRESA, 0, "Uy. Eso no lo tenía que decir."],
			[N, 0, 0, "Tira de la bufanda. La valla cruje. La bufanda, no.", [
				["Desengancharlo", [
					[M, ALEGRE, DEDO, "Quieto, que la rompes. Ya está. ¿Quién te la ha tejido?"],
					[C, RUBOR, 0, "Yo. Por eso no se rompe: tiene más nudos que lana."]]],
				["Preguntar qué es «lo nuestro»", [
					[M, PIENSA, LIBRO, "¿Y qué es lo vuestro, Migas?"],
					[C, RUBOR, 0, "No lo sé. Cuando lo pregunto me dicen que soy pequeño. Y mido tres metros."]]]]],
			[N, 0, 0, "Echa a correr. A los diez pasos se para, vuelve y le pone algo en las manos."],
			[C, RUBOR, 2, "Por lo de las coles. Le falta un mordisco, pero es pequeño."],
			[N, 0, 0, "Es un bollo del tamaño de una almohada. Todavía está caliente."],
			[M, SORPRESA, DEDO, "Caliente… Entonces no viven lejos."],
			[M, PIENSA, LIBRO, "Donde hay un explorador hay un campamento. Y se ha ido hacia poniente, por la nieve."],
		],
	},
	&"tiendas": {
		"titulo": "El campamento", "de": "Los ogros, capítulo 2", "lugar": "La cordillera, a poniente",
		"fondo": "campamento", "musica": &"twilight", "solo": true, "reta": true,
		"pagina": ["", "«La tienda. NO ROMPER.»"], "dibujo": true,
		"guion": [
			[N, 0, 0, "Cuatro tiendas cosidas con retales y una olla del tamaño de un carro. Nadie a la vista."],
			[M, PIENSA, DEDO, "¿Hola? Vengo a devolver un bollo."],
			[N, 0, 0, "Nadie contesta. El guiso hace «cloc»."],
			[M, NORMAL, POCION, "Nabo, tomillo y… ¿canela? ¿Quién le echa canela a un guiso?"],
			[N, 0, 0, "Prueba otra cucharada. Para asegurarse. Y otra."],
			[M, RUBOR, DEDO, "Vale. Hay que echarle canela."],
			[N, 0, 0, "En la tienda grande hay un dibujo clavado con mucho cuidado, a la altura de alguien pequeño."],
			[PAGINA],
			[M, SORPRESA, LIBRO, "Es el emporio. Y esa del sombrero soy yo."],
			[M, PIENSA, LIBRO, "«No romper». Pues el otro día se llevaron media valla por delante."],
			[N, 0, 0, "Debajo hay una lista: «1. Bajar. 2. Llamar a la puerta. 3. Pedir lo nuestro»."],
			[N, 0, 0, "El dos está tachado. Al lado pone: «La puerta es muy pequeña. Se rompe»."],
			[M, SORPRESA, LIBRO, "No venían a asaltarnos. Venían a… ¿llamar?"],
			[N, 0, 0, "En la última línea, con otra letra: «Probar de noche, para no molestar»."],
			[M, PIENSA, DEDO, "De noche. A oscuras. Con esos pies. Se van a llevar el huerto entero.", [
				["Los esperamos esta noche", [
					[M, ORGULLO, DEDO, "Pues los esperamos con las luces puestas. Y que nadie pise las coles."],
					[N, 0, 0, "Se va el sol. En la cordillera, alguien apaga la lumbre y pide silencio a gritos."]]],
				["Antes, unos faroles", [
					[M, NORMAL, LIBRO, "Primero, faroles por el patio. Lo que no se ve no se puede parar."],
					[N, 0, 0, "Deja el bollo junto a la olla. Le falta otro mordisco."]]]]],
		],
	},
	&"encargo": {
		"titulo": "Lo nuestro", "de": "Los ogros, capítulo 2", "lugar": "El campamento, antes de amanecer",
		"fondo": "campamento", "musica": &"lullaby",
		"guion": [
			[N, 0, 0, "La maga sube con un farol en una mano y una tapa de olla en la otra."],
			[C, SORPRESA, 0, "¿Vienes a pegarnos?"],
			[M, NORMAL, DEDO, "Vengo a devolveros esto. Se os cayó en mi tomatera."],
			[C, ALEGRE, 0, "¡Mi escudo!"],
			[N, 0, 0, "Detrás de las tiendas, cinco ogros enormes fingen que duermen. Uno ronca con la boca cerrada."],
			[M, PIENSA, LIBRO, "Migas, he visto vuestra lista. ¿Qué es «lo nuestro»?"],
			[C, PIENSA, 1, "Un encargo. Lo hicimos en tu tienda hace mucho. Mi abuela era así de pequeña."],
			[C, NORMAL, 1, "Lo pagamos y todo. Y dijeron: «Cuando esté, encendemos la luz y bajáis a por él»."],
			[M, SORPRESA, LIBRO, "Y la luz se apagó…"],
			[C, RUBOR, 1, "Subíamos a mirar cada noche, por turnos. Primero mi abuela. Luego mi madre. Ahora, yo."],
			[N, 0, 0, "Por un momento solo se oye la lumbre."],
			[M, RUBOR, LIBRO, "Y un día la encendí yo. Y os recibí a escobazos.", [
				["Pedirle perdón", [
					[M, RUBOR, DEDO, "Lo siento, Migas. Tendría que haber preguntado antes."],
					[C, ALEGRE, 0, "Nosotros tendríamos que haber llamado. Pero con el dedo pequeño."]]],
				["Prometerle el encargo", [
					[M, ORGULLO, DEDO, "En mi tienda no se queda un pedido sin entregar. Tarde lo que tarde."],
					[C, SORPRESA, 0, "¿De verdad? ¿Aunque sea de los grandes?"]]]]],
			[M, PIENSA, LIBRO, "¿Y qué era? ¿Qué encargasteis?"],
			[C, RUBOR, 0, "No me lo dicen. Los mayores solo hablan de eso cuando suena el tambor."],
			[M, PIENSA, DEDO, "¿Qué tambor?"],
			[C, PIENSA, 0, "El que perdimos. Se cayó en un sitio con mucha agua y muchas ranas."],
			[C, ORGULLO, 1, "Toma, el dibujo. Para que lo pongas en la tienda. Ya no hace falta que diga «no romper»."],
			[N, 0, 0, "En el camino de vuelta, la maga deja el farol encendido. Por si alguien quiere mirar."],
		],
	},
	&"tambor": {
		"titulo": "El tambor", "de": "Los ogros, capítulo 3", "lugar": "La ciénaga, donde más ranas hay",
		"fondo": "cienaga", "musica": &"twilight", "solo": true, "reta": true,
		"guion": [
			[N, 0, 0, "Mucha agua y muchas ranas. Y, en medio del barro, algo redondo del tamaño de una habitación."],
			[M, SORPRESA, DEDO, "¡El tambor de Migas!"],
			[N, 0, 0, "Tiene encima seis ranas. La más gorda bota, y todo el pantano hace «bom»."],
			[M, PIENSA, LIBRO, "Entonces no eran truenos. Llevo un año recogiendo la ropa por culpa de una rana."],
			[N, 0, 0, "Tira de él. El tambor no se mueve. Tira más. La que se hunde es ella."],
			[M, RUBOR, DEDO, "Vale. Este se queda aquí."],
			[N, 0, 0, "Por un roto del parche se ve otro tambor, pequeño, guardado dentro del grande. Pone: «Para ensayar»."],
			[M, ALEGRE, DEDO, "Tú sí que cabes por la puerta."],
			[N, 0, 0, "Las ranas la miran. La maza está ahí mismo. La niebla empieza a subir."],
			[M, PIENSA, LIBRO, "Los mayores solo hablan del encargo cuando suena. ¿Y si lo toco?", [
				["Tocarlo", [
					[N, 0, 0, "Bom. Bom, bom. Suena tan bonito que da otro más, de propina."],
					[N, 0, 0, "En la cordillera se apagan todas las lumbres a la vez. Luego se oyen pies. Muchos."],
					[M, SORPRESA, DEDO, "Ay. ¿Qué he dicho?"]]],
				["Hoy no", [
					[M, NORMAL, LIBRO, "Mejor cuando tenga a todos en casa. Con esta niebla no se ve ni el sombrero."],
					[N, 0, 0, "La rana gorda bota otra vez, decepcionada. Bom."]]]]],
		],
	},
	&"cena": {
		"titulo": "Lo que dice el tambor", "de": "Los ogros, capítulo 3", "lugar": "El huerto, cuando levanta la niebla",
		"fondo": "camino", "musica": &"lullaby", "pagina": ["Medio resguardo", "«Vale por un encargo de los grandes. Pagado. Se entrega cuando esté la otra mit…»"],
		"guion": [
			[N, 0, 0, "Se va la niebla. Hay ogros sentados por todo el camino, sin aliento. Cada uno trae una cuchara."],
			[M, SORPRESA, DEDO, "¿Por qué lleváis todos cuchara?"],
			[C, SORPRESA, 0, "¡Porque has tocado «a cenar»!"],
			[M, RUBOR, LIBRO, "¿Cómo que he tocado «a cenar»?"],
			[C, ORGULLO, 0, "Un golpe es «ven». Dos, «ven corriendo». Y tres y uno de propina, «a cenar, que se enfría»."],
			[M, PIENSA, LIBRO, "Y por eso ibais derechos a las coles."],
			[C, RUBOR, 0, "Pensábamos que era la ensalada."],
			[N, 0, 0, "Una ogra muy vieja, con dos agujas de punto en el moño, se ríe hasta que tiene que sentarse."],
			[N, 0, 0, "—Hacía sesenta años que nadie nos llamaba a la mesa —dice la abuela de Migas.", [
				["Sacar la olla grande", [
					[M, ALEGRE, DEDO, "Pues no se diga que he llamado para nada. ¡Migas, trae platos! ¡O barreños!"],
					[N, 0, 0, "Hay sopa para todos. Le echa canela."]]],
				["Ofrecerles las coles", [
					[M, NORMAL, DEDO, "Bueno. Una col. Una para todos."],
					[N, 0, 0, "La parten en diecinueve trozos, con muchísimo respeto."]]]]],
			[N, 0, 0, "Con la cuchara rebañada, la abuela saca del moño un papel doblado mil veces."],
			[PAGINA],
			[M, SORPRESA, LIBRO, "¡Es un resguardo de mi tienda! Pero está partido."],
			[C, PIENSA, 1, "Media se la quedaba quien paga. La otra, quien lo hacía."],
			[M, PIENSA, LIBRO, "¿Y quién lo hacía?"],
			[N, 0, 0, "—El herrero. En la fragua que no se apaga —dice la abuela—. Era nuestra, antes de ser de nadie."],
			[C, ALEGRE, 0, "Quédate el tambor de ensayar. Con ese solo se puede decir «a bailar»."],
			[N, 0, 0, "Se van monte arriba, en fila y sin pisar una sola col."],
		],
	},
}


static func de_lugar(id: StringName) -> int:
	for i in CAPITULOS.size():
		if CAPITULOS[i].lugar == id:
			return i
	return -1
