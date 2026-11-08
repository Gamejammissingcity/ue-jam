"""Generate the bilingual narrative catalogue from the supplied workbook extraction."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
source = json.loads((root/'Content/Narrative/CopySource.json').read_text(encoding='utf-8'))
scenes_en = '''A river blocks the road. The wooden bridge on its bank has fallen into disrepair and looks long abandoned.
You see an intact bridge reflected in the river... Shall you take a closer look?
Before you can make out the scene, a chill brushes your calves. You open your eyes to find clear water flowing around your legs.
Goodness, the bridge is completely submerged. A little boat is even caught in its middle, evidently carried here by the swollen river.
You need to find a way to move the boat.
A lever. It seems to control the sluice gate.
You did it! The sluice opens. After so many years, the river that once carried great fleets awakens. Its stagnant waters rush downstream, taking the little boat where it belongs.
The way is clear.
You begin to understand how this place works. Water holds another world.
Just as the innkeeper said, the old town's reflection lies beneath the water, inseparable from its present. The two worlds pull at and reshape each other. Every action here sends a ripple through the other side.
You've learned how it works. Time to explore!
Doctor: A visitor? Looking for a way out? I see... Perhaps you could look in the attic. It's sealed off, though. You'll have to find your own way in.
Your recent experience gives you an idea: look for water.
A well. Almost dry, but a well all the same. It will have to do.
You've found the sluice lever!
You release the water... The well fills, and a reflection appears in its rippling surface.
You have entered the reflected world.
Before you is what looks like a natural staircase.
You climb into the attic. Light draws drifting dust through the air. Long-untrodden boards stretch quietly beneath your feet. In this timeless stillness, you feel the thrill of uncovering an old secret.
Of course, you only want to find the right road out. Yes, yes, you remember your purpose. But who could resist the history of a town like this... when it is so close at hand?
A parrot feather, still glossy. It seems to belong to a local species.
A badly worn bronze clock. The inscription on its base is barely legible. The foreign writing is hard to translate; only the final word is recognizable, a name written in the local language.
A letter.
In the dazzling sunlight, the clock tower seems dreamlike and sacred. To reach such a lofty, elusive building, you feel you must climb steps among the clouds.
The bound surface of the water gives no response.
The stairs seem able to change direction. Clearly, they have led many people astray. But taking a wrong turn is perfectly natural... If you can change course, what harm is there?
Some roads are only clear from the other side. From within, it can be hard to see your own situation.
Strike! Break through the barrier.'''.splitlines()
dialogue_en = '''What lovely weather at last, don't you think?
Ah, I really hate to see you go.
We've had such good conversations during your stay! I even told you the stories about this town... I've come to think of you as a friend.
Oh, you're leaving now, are you?
Head forward, turn left, and cross that bridge.
Though you can't cross it now, it used to be an important link to the town center.
If you're heading to the town center, that bridge is the way.
How lively the town center was... Before the bridge was built, the river carried countless foreign trading ships! Caravan after caravan came into town, bringing so many wonderful new things.
At their suggestion, the town even built a clock tower in the center.
Locals and visitors alike must consider what this town used to be... How could we forget? Remember the past, learn from it, and you can find the right road.
You remember the story I told you, don't you?
You're clever. You'll understand what I mean. I want to see my friend leave safely.
Safe travels, my friend.
You're late with the herbs again! I don't care for people who can't keep time—
Oh, a new visitor? I've mistaken you for someone else.
A new face. You're not from this town, are you?
Leaving town, are you? Then fetch the old medicine delivery records from my attic first. You'll find what you need there.
They're many years old. I wonder whether the paper has turned yellow and brittle. If you can't bring it down safely, just read it and tell me what it says.
Yes, yes, as you've seen, the way there is blocked now.
Perhaps you can find another way? You may already know this town's secret—
Yes, water. Look for somewhere with water. In the reflections of the past, you may find your answer.
You found it! You're clever. I'm sure you can understand this town's secret and find your way out.
Tell me what you saw.
So deliveries used to come through the alley behind the clock tower to the Flower Street Apothecary. That road has been closed for years.
Now they have to take a long detour... That's why the delivery fellow is always late! I'm quite unhappy about that.
When will they reopen the clock tower's back alley? It was an essential route. I suppose it's a market now.
Oh, you also saw a clock and a framed parrot feather?
Wonderful to own such a precise instrument, isn't it? When my mother gave it to me as a child, I was overjoyed.
Later, of course, I learned that my family had traded our long-kept parrot for it with a visiting merchant fleet. You can imagine how a child reacted to that.
The town had seen few outsiders back then. They brought all sorts of novelties. Eventually, almost every household exchanged its time-calling bird for a clock.
More and more outsiders came... Perhaps that wasn't entirely bad. The town certainly changed a great deal. Of course, not all the changes were good.
You can imagine what it was like. Those newcomers practically ruined the town.
I miss the town as it was. Beautiful, quiet, ancient, with its own way of life and its own order.
But there was little we could do.
You may have heard of our famous Golden Bananas. They're a local specialty: bright skins and sweet, soft flesh. I could spend an hour praising them and still not be done.
Naturally, they won over every visitor too. Some even settled here for them, planting vast orchards and shipping a constant harvest around the world.
Then some unfortunate things happened... No, not the rain. Did the innkeeper tell you about it? That makes sense. He does talk a lot.
The rain... Well, that too. The rainy season was unusually long that year, and the storms were fierce. We moved to higher ground.
What happened afterward? You can go and see for yourself. You're not far from the way out. All in all, things are all right.
The way out? You'll find the right road. Remember what you've seen.
Why not visit the clock tower? It's the highest place in town. You can see every building, road, tree, and river. You can also sit in its archive room and think through your choices.
You need to choose the right road out.
The old bridge connects the inn and the town center.
There is a clock tower in the town center.
The clock tower's back alley was once the essential route to the Flower Street Apothecary.
The clock tower's back alley has now become a market.
You have chosen the right road.
You leave the town.
As a traveler, you seem to have taken part in the town's history by bringing it to life again.
You understand the town's secret now. Water reflects the town of the past, the other face of its present. To find the right way out, you must consider both.
That makes sense. If a civilization forgets its former self, it too may struggle to find its way forward. Don't you think?
Life here continues onward. Beneath the mirrorlike water, its ancient silhouette still shimmers faintly.
And you have found your way out and left this place.
Enjoy your journey, my friend.'''.splitlines()
intro_en = "You are a traveler, forced by relentless rain to shelter in this town's only inn. Unable to go outside for days, you pass the time listening to the innkeeper's stories.\nHe tells you that the town was once a city swallowed by torrential rain. Even now, after every rainy season, its reflection appears in the water—but the reflected city belongs to the past. You dismiss the tale as an exaggeration.\nThe rain has stopped. It's time to leave town. ...But why does something feel different?\nUse the differences between the present town and the reflected city to find the right road out."
entries = {'INTRO': (source['xl/worksheets/sheet1.xml'][1]['B2'], intro_en)}
scenes = [r for r in source['xl/worksheets/sheet3.xml'][1:] if any(k.startswith('C') for k in r)]
dialogue = [r for r in source['xl/worksheets/sheet4.xml'][1:] if any(k.startswith('D') for k in r)]
assert len(scenes) == len(scenes_en), (len(scenes),len(scenes_en))
assert len(dialogue) == len(dialogue_en), (len(dialogue),len(dialogue_en))
for row, en in zip(scenes, scenes_en):
    entries[next(v for k,v in row.items() if k.startswith('A'))] = (next(v for k,v in row.items() if k.startswith('C')), en)
for row, en in zip(dialogue, dialogue_en):
    cell = next(k for k in row if k.startswith('D'))
    entries[cell] = (row[cell], en)
def text(s): return 'TEXT('+json.dumps(s,ensure_ascii=False)+')'
dest = root/'Source/WaterMirrorTown'
(dest/'WMAuthoredCopyData.inl').write_text('\n'.join('{'+','.join(map(text,(key,zh,en)))+'},' for key,(zh,en) in entries.items())+'\n',encoding='utf-8')
(root/'Content/Narrative/BilingualCopy.json').write_text(json.dumps(entries,ensure_ascii=False,indent=2),encoding='utf-8')
print('Imported bilingual entries:',len(entries))
