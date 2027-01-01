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
## lugar; `recuerdo` y `receta`: lo que se gana con la batalla. Con `entrega` no la hay: lo
## que se lleva al lugar es ese objeto.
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
	{"lugar": &"fragua", "titulo": "La fragua", "oleadas": [[2, 3, 0], [3, 3, 1], [2, 4, 2]], "noche": false, "coraza": true,
		"lados": [[&"oeste"], [&"sur", &"oeste"], [&"norte", &"oeste"]],
		"despues": &"resguardo", "monedas": 1400, "fama": 28, "plano": &"", "recuerdo": &"deco_yunque_ogro",
		"aviso": "El hierro no se abre a golpes. Haz clic en las ascuas que caen: van solas a por una coraza."},
	{"lugar": &"trono", "titulo": "El último pedido", "oleadas": [[4, 3, 0], [3, 4, 1], [2, 3, 1]], "noche": true, "rey": true,
		"lados": [[&"oeste"], [&"norte", &"oeste"], [&"oeste"]],
		"despues": &"sopa", "monedas": 2000, "fama": 35, "plano": &"", "recuerdo": &"deco_taza_rey", "receta": &"craft_farol_cordillera",
		"aviso": "Cuando el Rey sopla se apagan los faroles. Haz clic en uno para volver a encenderlo."},
	{"lugar": &"cima", "titulo": "La entrega", "oleadas": [], "noche": false, "entrega": &"farol_cordillera",
		"despues": &"luz", "monedas": 3000, "fama": 50, "plano": &"", "recuerdo": &"deco_farol_migas",
		"aviso": "Falta la luz. El farol de la cordillera se hace en la Forja Mística, con algo de cada rincón de la isla."},
]

## Migas: 0 manos juntas, 1 con el dibujo, 2 con el bollo. Tizón: 1 el resguardo, 2 el
## martillo. El Rey: 1 la taza, 2 el bollo. `quien`: el actor, si no es Migas. `reta`: la
## primera respuesta empieza la batalla.
const TIZON: Array = [&"ogro_tizon", "Tizón"]
const REY: Array = [&"ogro_rey", "El Ogro Rey"]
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
	&"fragua": {
		"titulo": "La fragua", "de": "Los ogros, capítulo 4", "lugar": "Las tierras de ceniza, al lado del fuego",
		"fondo": "fragua", "musica": &"twilight", "reta": true, "quien": TIZON,
		"guion": [
			[N, 0, 0, "El fuego ruge, el yunque suena y un ogro muy viejo canta. Desafina con muchísima seguridad."],
			[M, NORMAL, DEDO, "¿Hola? Busco al herrero."],
			[C, NORMAL, 2, "Pues ya está. Tizón, para servirte. Cuidado con el cubo, que muerde."],
			[N, 0, 0, "El cubo no muerde. Pero ella ya ha dado el salto."],
			[M, PIENSA, LIBRO, "En la villa dicen que esta fragua no la alimenta nadie."],
			[C, ORGULLO, 2, "La alimento yo. Lo que pasa es que nadie pregunta."],
			[M, ORGULLO, LIBRO, "Traigo medio resguardo. Creo que tienes la otra mitad."],
			[C, SORPRESA, 0, "Sesenta años. Sesenta años con él en el delantal, por si llamaban."],
			[N, 0, 0, "Se palpa un bolsillo. Se palpa el otro. Pero no saca nada."],
			[C, PIENSA, 0, "Antes, una cosa. La luz de esa tienda, ¿la has encendido tú?"],
			[M, NORMAL, DEDO, "Sí. Me costó tres cerillas."],
			[C, ORGULLO, 2, "Entonces sabrás de calor. Mis chicos bajarán con coraza, y el hierro no se abre a golpes."],
			[C, NORMAL, 0, "Se abre arrimándole una brasa. Yo te las voy mandando desde aquí."],
			[M, SORPRESA, DEDO, "¿Me vas a tirar brasas al huerto?"],
			[C, ALEGRE, 0, "¡Con cariño!", [
				["Que bajen", [
					[M, ORGULLO, DEDO, "Hecho. Pero las coles, ni tocarlas."],
					[N, 0, 0, "Ladera arriba, alguien enorme intenta ponerse un casco con los cuernos puestos."]]],
				["Hoy no", [
					[M, NORMAL, LIBRO, "Otro día. Hoy no llevo ropa de que me tiren brasas."],
					[C, NORMAL, 2, "El hierro sabe esperar. Y yo: mira qué barba."]]]]],
		],
	},
	&"resguardo": {
		"titulo": "La otra mitad", "de": "Los ogros, capítulo 4", "lugar": "La fragua, con los cascos en remojo",
		"fondo": "fragua", "musica": &"lullaby", "quien": TIZON,
		"pagina": ["El resguardo, entero", "«Vale por un farol que se vea\ndesde la nieve. Para que los\npequeños encuentren el camino\na casa.»"],
		"guion": [
			[N, 0, 0, "La maga sube con los cascos en una carretilla. Y con una col chamuscada, para que conste."],
			[C, ALEGRE, 2, "¡Ni una abolladura! A golpes los habrías roto. Con una brasa se abren, y luego se cierran."],
			[M, PIENSA, LIBRO, "Como las cartas."],
			[C, RUBOR, 0, "Como casi todo el mundo."],
			[N, 0, 0, "Del bolsillo de dentro del delantal saca medio papel. Está planchado."],
			[C, NORMAL, 1, "Toma. Las dos mitades van juntas."],
			[PAGINA],
			[M, SORPRESA, LIBRO, "Un farol."],
			[C, PIENSA, 0, "El hierro lo hice yo. Sigue puesto en la cima, vacío. Lo vuestro era la luz."],
			[M, RUBOR, LIBRO, "Y la tienda cerró antes."],
			[C, PIENSA, 0, "Lo encargó una madre. Su pequeño se perdió una noche de nieve y volvió al alba, con una taza."],
			[M, SORPRESA, DEDO, "¿Una taza?"],
			[C, RUBOR, 0, "No quiso decir de dónde la había sacado. Luego creció, y ahora no deja subir a nadie.", [
				["¿Quién es?", [
					[M, PIENSA, DEDO, "¿Quién no deja subir?"],
					[C, NORMAL, 2, "El que manda. Está sentado en un trono de hielo. Yo creo que por eso está de mal humor."]]],
				["¿Por dónde se sube?", [
					[M, PIENSA, LIBRO, "¿Por dónde se va a la cima?"],
					[C, NORMAL, 2, "Por delante del trono del Rey. El camino lo hice yo, y lo hice fatal."]]]]],
			[M, ORGULLO, LIBRO, "Pues habrá que pedir paso. Con educación y con el resguardo."],
			[C, ORGULLO, 0, "Llévate este yunque. Es de bolsillo."],
			[N, 0, 0, "De bolsillo de ogro. La maga lo baja rodando."],
		],
	},
	&"trono": {
		"titulo": "El último pedido", "de": "Los ogros, capítulo 5", "lugar": "La cordillera, donde acaba el camino",
		"fondo": "trono", "musica": &"twilight", "reta": true, "quien": REY,
		"guion": [
			[N, 0, 0, "Un trono de hielo. Dos braseros apagados. Ni una sola luz."],
			[M, NORMAL, LIBRO, "Buenas noches. Vengo por un pedido."],
			[C, ORGULLO, 0, "No hay ningún pedido."],
			[M, ORGULLO, LIBRO, "Tengo el resguardo. Entero."],
			[N, 0, 0, "El Rey mira el papel. Mira a otro lado. Vuelve a mirar el papel."],
			[C, PIENSA, 0, "Lo anulo. Soy el Rey. Puedo anular cosas."],
			[M, NORMAL, DEDO, "Está pagado, majestad. Lo pagado no se anula: se entrega."],
			[C, ORGULLO, 0, "¡Aquí no hace falta luz! Llevamos sesenta años sin ella y vemos de maravilla."],
			[N, 0, 0, "Se levanta, muy digno, y tropieza con un brasero."],
			[M, PIENSA, LIBRO, "Cada noche baja alguien a mirar mi ventana. ¿Usted también?"],
			[C, SORPRESA, 0, "¡Yo no! ¡Y los jueves, menos!"],
			[M, PIENSA, DEDO, "Los jueves."],
			[C, RUBOR, 0, "He dicho que menos."],
			[C, ORGULLO, 0, "Esta noche bajo yo con todos. ¡Y voy a apagar hasta el último farol!", [
				["Yo los vuelvo a encender", [
					[M, ORGULLO, DEDO, "Usted sople. Yo traigo cerillas."],
					[N, 0, 0, "El Rey coge aire para contestar. Se vuelan el sombrero, el resguardo y un ogro pequeño."]]],
				["Hoy no", [
					[M, NORMAL, LIBRO, "Otra noche, majestad. Y abríguese."],
					[C, RUBOR, 0, "Gracias. Digo… ¡hum!"]]]]],
		],
	},
	&"sopa": {
		"titulo": "La taza", "de": "Los ogros, capítulo 5", "lugar": "El emporio, muy tarde",
		"fondo": "tienda", "musica": &"lullaby", "quien": REY,
		"guion": [
			[N, 0, 0, "El Rey se ha quedado sin aire en medio del patio, con la corona torcida. Y está nevando."],
			[N, 0, 0, "Así no se deja a nadie. Entra de lado. La puerta cruje, pero entra."],
			[M, NORMAL, DEDO, "Siéntese. Mejor en el suelo. Queda sopa."],
			[C, SORPRESA, 0, "¿De la de… canela?"],
			[M, SORPRESA, LIBRO, "¿Cómo lo sabe? Lo de la canela lo copié de la olla de ustedes."],
			[C, RUBOR, 0, "Y nosotros, de la vuestra."],
			[N, 0, 0, "Del forro de la capa saca una taza. En su mano parece un dedal. Lleva pintada una tienda."],
			[C, PIENSA, 1, "Me perdí una noche, en la nieve. Vi una luz y bajé. Una señora con sombrero me puso sopa."],
			[M, SORPRESA, LIBRO, "El pequeño era usted."],
			[C, RUBOR, 1, "Mi madre encargó el farol al día siguiente. Para que no se perdiera nadie más."],
			[M, PIENSA, LIBRO, "¿Y por qué no lo quiere?"],
			[N, 0, 0, "Tarda en contestar. La taza da tres vueltas entre sus dedos."],
			[C, RUBOR, 1, "Porque, si hay luz arriba, ya nadie tendrá que bajar. Y yo quería volver.", [
				["Para venir basta con llamar", [
					[M, ALEGRE, DEDO, "No hace falta perderse para venir. Basta con llamar. Con el dedo pequeño."],
					[C, SORPRESA, 1, "¿Y ya está? ¿Sesenta años y era eso?"]]],
				["Ponerle más sopa", [
					[N, 0, 0, "Le llena la taza. Se lo piensa. Le da la olla."],
					[C, ALEGRE, 0, "Está igual. Está exactamente igual."]]]]],
			[C, NORMAL, 0, "Sube a la cima. Nadie te va a parar. Y toma: lo apuntó mi madre, para la luz."],
			[M, PIENSA, LIBRO, "«Ascuas en una jaula y algo de cada rincón. Así, se pierdan donde se pierdan, les sonará»."],
			[M, ORGULLO, LIBRO, "Esto es una receta. Y esto lo sé hacer."],
			[C, RUBOR, 1, "La taza era vuestra. Te la devuelvo sesenta años tarde, pero fregada."],
		],
	},
	&"cima": {
		"titulo": "La cima", "de": "Los ogros, capítulo 6", "lugar": "Lo más alto de la cordillera",
		"fondo": "cima", "musica": &"dawn", "solo": true, "x": 20.0,
		"guion": [
			[N, 0, 0, "No hay nada más alto que esto. Salvo el farol."],
			[M, SORPRESA, DEDO, "Madre mía. Ahí dentro cabe mi cocina."],
			[N, 0, 0, "No tiene ni una mota de óxido. Alguien sube cada invierno a quitarle la nieve."],
			[N, 0, 0, "En la portezuela hay un gancho, a la altura justa de alguien con sombrero."],
			[M, RUBOR, LIBRO, "Lo pusieron para quien viniera de la tienda."],
			[M, PIENSA, DEDO, "Desde aquí se ve mi ventana. Y yo, desde allí, nunca he visto nada."],
			[N, 0, 0, "Abajo, en la villa, se encienden las luces. Una, otra. La del emporio, la última."],
			[M, ORGULLO, LIBRO, "Bueno. Ascuas en una jaula, y algo de cada rincón de la isla. Manos a la obra."],
		],
	},
	&"luz": {
		"titulo": "La entrega", "de": "Los ogros, capítulo 6", "lugar": "La cima, con todo el mundo",
		"fondo": "cima_luz", "musica": &"dusk",
		"guion": [
			[N, 0, 0, "Ha subido todo el mundo. Los ogros, en fila. La villa, detrás, con mantas y un gato."],
			[C, SORPRESA, 0, "¿Es ese? ¡Pero si cabe en una mano!"],
			[M, ORGULLO, DEDO, "Las luces buenas empiezan pequeñas."],
			[N, 0, 0, "Lo cuelga del gancho. No pasa nada. Y luego la nieve se pone naranja."],
			[N, 0, 0, "El farol grande se va llenando despacio, como quien respira hondo."],
			[C, ALEGRE, 0, "¡Se ve mi casa! ¡Y la tuya! ¡Las dos a la vez!"],
			[N, 0, 0, "—Aprendí a contar mirando si había luz —dice la abuela—. Ya puedo dejar de contar."],
			[N, 0, 0, "Tizón le da un golpecito al hierro. Suena bien. Luego se suena él, que suena peor."],
			[N, 0, 0, "El Rey no dice nada. Tiene a un ogro pequeñísimo dormido en la corona."],
			[C, PIENSA, 1, "Oye. Y ahora que ya no hay que bajar a mirar… ¿puedo bajar igual?", [
				["Todos los días", [
					[M, ALEGRE, DEDO, "Todos los días. Hay silla. Bueno, hay suelo."]]],
				["Con una condición", [
					[M, ORGULLO, DEDO, "Con una condición: que llames."],
					[C, ORGULLO, 0, "Con el dedo pequeño. Lo he ensayado en una piedra. Ya no hay piedra."]]]]],
			[C, ALEGRE, 2, "¡Pues pongo un puesto en la villa! ¡De bollos!"],
			[C, NORMAL, 0, "Y dice el Rey que lo del huerto fue divertidísimo. Que si se puede repetir."],
			[M, RUBOR, DEDO, "Sin tocar las coles."],
			[N, 0, 0, "Esa noche, desde la ventana del emporio, se ven dos luces donde antes había una."],
			[N, 0, 0, "«Pedido entregado», apunta la maga. Y cierra el libro muy despacio."],
		],
	},
}


static func de_lugar(id: StringName) -> int:
	for i in CAPITULOS.size():
		if CAPITULOS[i].lugar == id:
			return i
	return -1
