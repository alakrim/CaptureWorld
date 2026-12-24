class_name Voices
## How the people of the village speak when no task is at hand. Each has a way of their own, and most of what they say is
## only talk: Maren is warm, wanders off and feeds everybody; Tovik uses as few words as he can; Iselle is quick, brags and
## jokes; Anselm is careful, polite and worries. Keep it so when adding lines, and leave the proverbs out.

const WAITING := {
	"npc_elder": "How is \"%s\" coming along? No rush, dear. Did you eat?",
	"npc_smith": "\"%s\". Not done yet. Go on.",
	"npc_scout": "Still on \"%s\"? I'd have been back by now. Kidding! Mostly.",
	"npc_healer": "Is it about \"%s\"? You're not hurt, are you? Then take all the time you need."}
const KNOCK := {
	"npc_elder": "Who is it? Oh, it's you. It's the middle of the night, dear. Is something on fire?",
	"npc_smith": "Closed.",
	"npc_scout": "Wha... is it morning? It's not morning. Go away. Come back with breakfast.",
	"npc_healer": "One moment! Is it bleeding? Is it broken? Oh. Nothing? Well. Good. Good night, then."}
const SMALL := {
	"npc_elder": ["I had something to tell you. It'll come back to me. Have a biscuit.",
		"That one of yours was at my planter again. I gave it a carrot. Don't tell Anselm.",
		"Is it Tuesday? It feels like a Tuesday.",
		"Go east if you like trees and west if you like water. And take a scarf either way.",
		"When I was your age we had one bondstone between six of us. We took turns. I always lost it."],
	"npc_smith": ["Busy.",
		"Ore's better the further north you go. So are the things that bite.",
		"Need something hit?",
		"You're standing in my light.",
		"Bring wood. I'm always out of wood."],
	"npc_scout": ["If the ground looks different, so do the beasts. Check your map before you go stamping in.",
		"I saw a beast THIS big yesterday. All right, this big.",
		"Race you to the gate. No? You're no fun.",
		"Found a cave last week. Something growled. I decided it was somebody else's cave.",
		"Tovik says I talk too much. Do I talk too much? Don't answer that."],
	"npc_healer": ["Please drink some water. You look like you haven't had any water.",
		"Give them the food they like. I keep a list, if you'd care to see the list.",
		"I heard thunder. Did you hear thunder? Perhaps it was Tovik.",
		"I'm out of bandages again. It's Iselle. It's always Iselle.",
		"Your beast sneezed. It's probably nothing. If it sneezes again, come straight to me."]}
static var _turn := {}

static func waiting(id: String) -> String: return WAITING[id] if WAITING.has(id) else Towns.person(id).waiting
static func knock(id: String) -> String: return KNOCK[id] if KNOCK.has(id) else Towns.person(id).knock
## The next of a person's lines; the first one on a day depends on the day, so a visitor does not always hear the same.
static func small_talk(id: String) -> String:
	if not _turn.has(id): _turn[id] = int(Game.P.day)
	_turn[id] += 1
	if not SMALL.has(id):
		# in the towns every third thing they say is about somewhere worth looking; news of a finished task comes first
		var who := Towns.person(id); var told: Array = Game.P.get("heard", [])
		for q in who.get("after", {}):
			if q in Game.P.done and not id + q in told: Game.P["heard"] = told + [id + q]; return who.after[q][0]
		var n := int(_turn[id]); var hints: Array = who.hints
		return hints[(n / 3) % hints.size()] if n % 3 == 2 and not hints.is_empty() else who.small[(n - n / 3) % who.small.size()]
	return SMALL[id][int(_turn[id]) % SMALL[id].size()]
