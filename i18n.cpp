#include "i18n.h"
#include "pet.h"        // MED_COUNT
#include <Preferences.h>

Lang gLang = LANG_DEFAULT;

// The UI strings, English only (StarGotchi). ONE row, still indexed by StrId: append
// a StrId to the enum in i18n.h and its text at the SAME index here. No accents:
// the firmware's bitmap font has none.
static const char *const STRINGS[LANG_COUNT][STR_COUNT] = {
  {
    "Growing!", "Yum yum!", "It likes it!", "It's hungry!", "Needs a bath!",
    "Worn out...", "Feeling sad...", "A bit chubby...", "It's SHINY!!", "It's happy",
    "THANKS! Farewell", "It ran away...", "Bye! Waving goodbye...",
    "EGG", "Legendary egg!?", "Rare egg!", "Tap the egg...", "It moves!", "Almost there!",
    "DATABANK %u/%u",
    "%s%s Lv.%u",
    "Release %s?", "YES", "NO",
    "%u HITS", "STR +%u", "NEW RECORD!", "BEST: %u", "HIT FAST!",
    "SCORE: %u", "So much fun!", "+happiness",
    "SET TIME", "HOUR", "MIN", "swipe up: cancel", 
    "MEDAL!", "AWESOME!", "%u DAY STREAK!",
    "STREAK %u  best %u", "BOND", "FRUIT ???", "MEILOORUN", "JOGAN FRUIT", "MUJA FRUIT",
    "%s   AGE %lud", "tap name: rename",
    "BATTLE", "ATK", "DEF", "SPD", "WGT", "TRAIN STRENGTH",
    "MEDALS %d/%d", "tap: back",
    "NAME:", "tap to go back",
    "FOOD", "JOY", "ENE", "HYG",
    "BEST %u",
    "PROGRESS", "Lv.%u", "%u min to Lv.%u", "GROWTH", "Final form",
    "Ready to grow!", "All needs >=40 to grow",
    "Grows in %u lv.", "Slip-ups: %u",
    "ON", "OFF",
    "GROW!", "%s wants to tell you...", "%s feels abandoned...",
    "Grow?", "Keep form", "Say goodbye?", "Goodbye", "Stay together",
    "CHOOSE YOUR COMPANION",
    "No sprites", "Load them onto the SD",
    "HP", "IV %u",
    "MENU", "SETTINGS", "CLOSE", "PARTY %u/6", "- empty -", "%s joined the party!", "Party full: pick who to replace", "Let it go",
    "STATS", "TRAINING", "STRENGTH", "SPEED", "DEFENCE", "Grows on its own when happy",
    "MOVES", "- empty -", "Choose a move", "Tap a slot to change", "PWR %u", "STATUS",
    "%s wants to learn", "Do not learn",
    "%s used %s", "Super effective!", "Not very effective...", "It had no effect...",
    "%s missed!", "Critical hit!", "%s fainted!", "It hurt itself!",
    "%s: %s", "PARALYSED", "BURNED", "POISONED", "ASLEEP", "FROZEN", "CONFUSED",
    "You win!", "You lost...",
    "%s sends out %s", "Go, %s!", "BOSSES", "INSIGNIA %u/8", "PILOT",
 "SPEED +%u", "tap: change avatar", "%u earned in all", "EASY", "HARD", "CHOSEN %u/%u", "FIGHT", "LOCKED", "SQUAD", "%s defeated!", "NEW INSIGNIA!", "VOL %u", "BOX %u/%u", "swap with %s: pick a slot", "BOX", "BRING BACK", "only while an egg waits", "LAN BATTLE", "HOST", "JOIN", "searching...", "ready!", "different version", "host or join", "rival: %u mons", "the rival left", "waiting for the rival...", "AGAIN", "RUN", "where this egg comes from", "%s +%u", "trained as far as it can go", "CHOOSE A SECTOR", "RETIRE", "Retire it early?", "the next one grows a day later", "grows a day later",
   "NEEDS PACK", "RELEASE", "gone for good", "TO PARTY", "it will not join your party", "VOLUME",  "ABOUT", "BRIGHTNESS", "TEST",
    // Fun Pack
    "LEFT/RIGHT", "HIGH/LOW", "WHO IS IT?", "BERRY DROP", "MOLE POP", "JUMP ROPE", "DANCE", "HIDE+SEEK", "Which way will it look?", "Higher or lower?", "HIGHER", "LOWER", "Who is that?", "Tap left/right to move", "Tap them! Not the droid!", "Tap to jump!", "Tap on the beat!", "PERFECT", "GOOD", "MISS", "Where is it hiding?", "JOY +%u", "DEFENCE +%u", "YES!", "NOPE", "Tummy ache!", "Caught a cold!", "Grumpy...", "Bored...", "Zzz... lights on!", "Too sick to play!", "Feeling better!", "One more dose later", "Wait 10 minutes", "Now a bath!", "Yuck! Not sick", "MORE GAMES", "MINIGAMES",
    // Fun Pack
    "PUNCH BAG", "REACTION", "BALL GAME", "FUN",
    // coins and daily missions
    "CREDITS", "TODAY'S MISSIONS", "Share %u meals together", "Its favourite fruit", "Train together: %u games", "Base patrol: %u steps", "Clean up after the mission", "Show it kindness %u times", "A strength drill", "A speed drill", "A shield drill", "Score %u points", "From play today: %u/%u", "All of them: +%u extra", "HOW TO EARN", "Play and care", "+%u per 1000 steps", "First care of the day +%u", "Each mission +%u", "New insignia +%u", "Bedtime, light off +%u", "The Jawas are on their way!",
    // shop, bag and hats
    "JAWA SHOP", "INVENTORY", "HELMETS", "REBEL CAP", "SIDE BUNS", "EWOK HOOD", "PARKA HOOD", "FESTIVAL HAT", "FARMER HAT", "SITH HOOD", "LIFE DAY HOOD", "CANTINA HAT", "NABOO CROWN", "BUY", "NO", "OWNED", "Not enough credits", "Bought!", "WEARING", "HELMET OFF", "MOVE HELMET", "Nothing here yet", "DONE",
    // toys and decorations
    "TOYS", "DECOR", "OUT", "BALL DROID", "LOTH-CAT TOY", "PORG FLOAT", "HOLO BLOCKS", "EWOK DRUM", "TOY FIGHTER", "ENDOR FERN", "NABOO FLOWERS", "GLOW LAMP", "BUNK", "SUPPLY CRATE", "SITH LANTERN",
    // foods
    "FOOD", "MEALS", "SWEETS", "DRINKS", "MEDICINE", "RATION BAR", "BANTHA STEAK", "GUNGAN SOUP", "PORTION LOAF", "JOGAN CAKE", "PORG COOKIE", "HOTH SORBET", "BLUE MILK", "GREEN MILK", "None left: try the Jawas", "x%u",
    // bath and sleep menus
    "BATH", "QUICK WASH", "BUBBLE BATH", "SCRUB", "BRUSH", "Rub the dirt off!", "Squeaky clean!", "You need soap", "Buy a brush first", "SLEEP", "BEDTIME", "30 MIN NAP", "LULLABY", "CARE", "SOAP", "BRUSH",
    // places, garden, seasonal gifts
    "TRAVEL", "LANDING PAD", "MEDBAY", "HOMESTEAD", "WALK", "GO IN", "BACK", "HEAL", "Free today", "Good as new!", "It found %u credits!", "It found a fruit!", "A wild %s says hi!", "Ships everywhere! A nice walk", "Too tired", "PLANT", "HARVEST", "Buy some seeds", "Growing... %u%%", "SEED", "You picked: %s", "Night of the Sith: a gift!", "Happy Life Day! A gift", "Happy Galactic New Year!", "A holo-card for you!",
    // capsules, scenery, trophies, teeth, school, quiz, parents, talk
    "SCENERY", "MEADOW", "BEACH", "FOREST", "VOLCANO", "MOUNTAIN", "SNOW", "GRAVEYARD", "TROPHIES", "New trophy! +10", "100 meals", "50 games", "30 baths", "25 walks", "5 harvests", "1000 credits", "5 gear pieces", "6 decorations", "7-day streak", "Level 20", "10 lessons", "14 brushings", "Perfect quiz", "10 grab bags", "GRAB BAG", "%u left today", "You got: %s!", "2 soaps!", "2 seeds!", "%u credits!", "Come back tomorrow", "BRUSH TEETH", "Sparkly teeth!", "Already brushed twice today", "Tap to brush", "ARCHIVES", "STUDY", "NAV MATH", "How long?", "%u min", "Studying...", "Great work! +%u", "Great work!", "STOP", "%u out of 10!", "PARENTS", "Bedtime", "Games a day", "OFF", "Tap to change", "It's bedtime", "Enough games for today", "I'm hungry!", "I need a wash", "I'm sleepy...", "I don't feel well...", "Let's train!", "It's raining!", "It's snowing! Like Hoth!", "The farm crop is ready!", "You're my favourite pilot!", "What a great day!", "Shall we hit the archives?",
    // adventures, lake, kitchen, chores, piggy bank, diary, alarm
    "MUJA PIE", "MANDO STEW", "STAR PARFAIT", "NABOO LAKE", "ADVENTURE", "GALLEY", "FISH", "Waiting...", "A bite! Tap now!", "Too soon...", "It got away...", "You caught: %s", "a rusty droid part", "a gungan shell", "a glow pearl", "Prizes left today: %u", "Just for fun now", "FOREST PATH", "SUNNY BEACH", "MOUNTAIN TRAIL", "VOLCANO CAVE", "OPEN", "%u steps to go", "A chest! %u credits", "It found: %s", "Route complete! +10", "Walk with the ball!", "Missing ingredients", "Tap to stir!", "Ready: %s!", "CHORES", "SAVINGS", "LOGBOOK", "Make your bunk", "Do your lessons", "Tidy the quarters", "Help the crew", "Read a datapad", "Brush my teeth", "Thank you! +4", "Saved", "TAKE OUT", "+%u in %u days", "Save and earn interest every week", "Today", "Yesterday", "Ate %u times", "Played %u games", "Had %u baths", "Went for %u walks", "Went fishing %u times", "Studied %u times", "You did %u chores", "Earned %u credits", "We cooked together", "We went on an adventure", "Won a trophy!", "A rare grab bag!", "A quiet day", "ALARM", "ON", "Good morning!", "Tap to stop", "Time for bed!", "20 fish", "First route", "MEDBAY",
    // phase 12 games
    "MEMORY", "SIMON SAYS", "FLAPPY FLIGHT", "TILT MAZE", "Find the pairs", "Repeat the sequence", "Watch...", "Tap to fly", "Tilt the ball or drag",
    // phase 13: hats and the room
    "COOK HAT", "SMUGGLER HAT", "LOTH-CAT EARS", "SCOUT HELMET", "COMLINK SET", "IMPERIAL CAP", "JEDI HOOD", "PILOT HELMET", "TROOPER HELM", "MANDO HELMET", "FURNITURE", "QUARTERS", "VIEWPORT", "CHRONO", "HOLO POSTER", "SHELF", "CREW BENCH", "HOLOVID", "FISH TANK", "DATAPAD RACK", "FIRE PIT", "BANTHA RUG", "NABOO BLUE", "TATOOINE SAND", "HULL GREY",
    // phase 14
    "I want %s!", "I want to play!", "Let's go to the landing pad!", "I want a bath!", "Let's fish at the lake!", "Pet me!", "Wish granted! +5", "Feels lonely", "Having a great day!", "I missed you...", "Remembrance Day! +20", "%u months old!", "A hidden datacard! +5", "Scarif summer: a free sorbet!", "Personality: %s", "playful", "lazy", "a big eater", "shy",
    // phase 15
    "GAMES", "BRAIN", "ARCADE", "BALLOON POP", "SHAKE RACE", "CATCH", "BALANCE", "AFFINITY QUIZ", "SLIDE PUZZLE", "BUBBLES", "DRAWING", "Pop balloons, not bombs", "Shake the ball or tap fast", "Catch them, dodge droids", "Tilt, or touch a side", "How effective is it?", "Put 1 to 8 in order", "Tap groups of one colour", "DONE",
    // phase 16
    "GEAR", "GOGGLES", "MACROBINOCS", "SITH MASK", "TARGET SCOPE", "HOTH SCARF", "REBEL VEST", "HERO MEDAL", "BANDOLIER", "JEDI ROBE", "JETPACK", "SITH CLOAK", "MYNOCK WINGS", "Looking sharp!",
    // phase 17
    "SCARIF BEACH", "HOLO LIBRARY", "CANTINA BAND", "SENATE GALA", "HOLO-ARCADE", "JOB BOARD", "BUNKER", "A shell! +1", "No more shells today", "A sand bunker!", "Already built one today", "READ", "Enough holocrons today", "Enough music today", "BATTLE", "VICTORY", "LULLABY", "ENTER", "Come back next week", "No honours this time... +2", "Bronze honour! +5", "Silver honour! +10", "Gold honour! +20", "Gear, bond and joy count", "CANTINA SHIFT", "DROID REPAIR", "CARGO RUN", "3 h   +15", "It's out on a job", "Back at %u:%02u", "Back from the job! +15", "More jobs tomorrow", "MESSAGES", "No messages", "The quartermaster: 5 credits for you.", "A Jawa trader: a free cookie! Utinni!", "A moisture farmer: a seed for you.", "An astromech: bweep! (a soap)", "Your old mentor: 8 credits saved.", "A squadmate: miss you, let's play!",
    // phase 19
    "QUEST", "The stolen plans", "Feed the refugees", "Rescue the prisoner", "A song for the cantina", "Search the landing pad", "Search Scarif beach", "Ask at the holo library", "Catch something at the lake", "Cook a dish", "Eat a galley meal", "Open an adventure stop", "Visit the Medbay", "Get cleaned up", "Play a song in the cantina", "Play a game", "Study at the archives", "The next step tomorrow", "Quest complete! New gear", "Night of the Sith! A cookie", "Life Day: a warm blue milk!", "One year together! +50",
    // the photo album
    "ALBUM", "No photos yet", "Photo saved to the album!", "PHOTO",
    // the Nursery
    "NURSERY", "A day together: 40 credits", "LEAVE TWO", "Pick two friends", "PAY 40", "That one can't go", "See you tomorrow!", "Come back next week", "Ready in", "TAKE EGG", "An egg! It will be your next", "Your next egg", "GIVE BACK", "Tap again to give it back", "Their egg is at home now", "From the Nursery",
    // Wi-Fi
    "No Wi-Fi yet: set it up on the install page", "Wi-Fi: connecting...", "Clock set by Wi-Fi", "Wi-Fi: could not connect",
    // snow from New York
    "It's snowing in New York!", "Look, snow from New York!", "Snow from New York: ON", "Snow from New York: OFF",
    // restful nights
    "Sleeping: its needs are resting",
    // the try-on mirror
    "TRY ON", "How do I look?",
    // the arcade
    "PRIZES", "RECORDS", "Tickets", "You won it!", "Not enough tickets", "HOLO CAP", "TARGET VISOR", "HOLO CABINET", "WEEK", "BEST", "Bronze insignia!", "Silver insignia!", "Gold insignia!",
    // arcade trophies
    "10 gold insignia", "All 3 holo prizes",
    // what it says
    "My stomach is growling!", "Is it mess time yet?", "I'd even eat a ration bar", "A fruit, please!", "Something smells good...", "Running on empty here!",
    "I'm covered in sand!", "Can we have a wash?", "I smell like a bantha...", "Bubbles, please!", "Even a Jawa is cleaner", "Yawn... so sleepy.",
    "A quick nap in the bunk?", "My eyes are closing", "Long day on patrol...", "Will you tuck me in?", "I don't feel so good...", "I need some bacta",
    "Achoo! Space flu!", "Can we go to the Medbay?", "Some medicine, please", "Where did you go?", "Will you play with me?", "It's quiet without you...",
    "Don't leave me behind!", "Can I have a hug?", "Nothing happens out here...", "Let's run a drill!", "Let's go to the landing pad!", "Let's do something fun",
    "Race you to the hangar!", "What a lovely day!", "I'm so happy!", "I'm glad you're here", "Look what I can do!", "Today I'll be brave",
    "Bee-doo! La la la!", "We make a great team!", "I want to learn something", "I like our quarters", "Where to today, pilot?", "Tell me a story of the old days!",
    "I'm ready for anything!", "I'd follow you anywhere!", "You're my best friend", "Friends across the galaxy!", "You take good care of me", "A giant hug!",
    "Thank you for everything", "Everything's better with you", "You're one in a million", "Good morning!", "Did you sleep well?", "Breakfast time!",
    "A brand new day!", "Morning briefing, pilot!", "Good afternoon!", "How was your day?", "Snack time!", "Did you do your lessons?",
    "Good evening!", "It's nearly lights out", "What's in the galley tonight?", "Look, the stars are out", "It was a good day", "Sweet dreams...",
    "It's very late!", "Look at all those moons", "Bright as twin suns!", "The sun feels nice", "Shall we play outside?", "Clear skies for flying!",
    "So many clouds...", "That cloud looks like a ship", "Cloudy, like Bespin", "It's raining!", "Pitter patter...", "Rainy, like Kamino",
    "Puddle jumping?", "Thunder! Stay close to me", "What a storm!", "Was that a blaster or lightning?", "I can't see a thing!", "Foggy, like Dagobah",
    "How mysterious...", "It's snowing!", "Let's build a snow wampa!", "Snowflakes!", "Snowball fight!", "Snow all the way from New York!",
    "It's cold in New York!", "Hot as Tatooine!", "A Hoth sorbet, please!", "I need cold water", "Brr, it's like Hoth!", "I need a parka",
    "Warm blue milk?", "The farm crop is ready!", "The vaporators did it!", "Let's go harvest!", "Shall we study a bit?", "I love star charts",
    "Let's do the quiz!", "Let's go to the holo-arcade!", "I want more tickets!", "Shall we beat a record?", "I want a gold insignia!", "An egg is waiting at the Nursery!",
    "What will hatch?", "A holo-message came for us!", "Shall we play the message?", "Shall we continue our quest?", "One more quest step today!", "That job was hard work!",
    "I earned credits for us", "It's our anniversary month!", "Is there jogan cake?", "Another month together!", "The Sith walk tonight...", "Boo! Did I scare you?",
    "I love the Sith lanterns", "Happy Life Day!", "Will there be presents?", "Look at the Life Day orb", "Let's hunt for datacards!", "The Jawas hid something!",
    "Let's go to Scarif beach!", "Hooray for summer!", "I'll always be with you", "I trust you", "Together we're strong", "You're the best pilot",
    "I feel like I'm about to change...", "Something is happening to me!",
    // phase 31
    "A long bubble bath", "Brush its teeth", "A nap or a lullaby", "Eat a galley dish", "Win %u holo tickets", "Open a Jawa grab bag", "Play the affinity quiz", "Attend the Senate gala", "Visit the landing pad", "Reach an adventure stop", "Fish %u times at the lake", "Play on Scarif beach", "Check in at the Medbay", "Cook in the galley", "Tend the moisture farm", "Help the crew: %u chores", "Read a holocron", "Study at the archives", "Play with the cantina band", "Open a holo-message", "Put credits in savings", "Buy some food", "Trade with the Jawas", "Decorate the quarters", "Help the crew", "Trade at the sandcrawler", "Win holo tickets", "Walk 3000 steps", "The moisture farmer", "A droid's headache", "A quiet night at base", "A birthday on the base", "Repair the shield generator", "Learning to fly", "A night under two moons", "First day at the Temple",
    // phase 32
    "Sweep the poop", "Nothing to sweep", "Sweep the poop too!", "+%u clean", "All swept!",
    // phase 32b
    "All swept! +%u clean",
    // phase 33
    "Delete this photo?", "DELETE", "DELETE ALL", "Delete all but the favourites?", "Photo deleted", "You already have %u favourites",
    // phase 34
    "%s challenges you!", "Insignia %u of 8", "Elite %u of 4", "The final: the sector boss", "FIGHT!", "LATER",
    // phase 35
    "STEPS", "Today", "Last 7 days", "Steps to reach the boss", "Adventure route", "Total: %u steps", "Ready! Let's fight!", "MTWTFSS", "Every boss beaten!",
    // phase 36
    "Steps done! The challenge comes in %u days", "Steps done! The challenge comes tomorrow",
    // phase 36
    "Challenge in %u days", "Challenge tomorrow",
    // phase 40
    "%s! +%u credits", "Next prize at %u steps",
    // phase 43
    "2500 steps! A snack", "5000 steps! A great walk", "10000 steps! Stronger", "Beginner", "Deckhand", "Walker", "Scout", "Ranger", "Pathfinder", "Star Rover", "Trail Ace", "Legend",
    // phase 44
    "Patrol", "LURES", "Lure Mk1", "Lure Mk2", "Lure Mk3", "A wild %s!", "You caught %s!", "It went to the box.", "%s broke free!", "Team and box are full", "No lures: buy some in the shop", "You found a lure!", "The scanner picks something up!", "Walk %u more steps", "It's asleep right now", "Nothing on the scanner", "Use them on a Patrol",
    // phase 45
    "Trip", "On a trip", "Back home!", "%s set off on a trip!", "No more trips today", "Too late: try tomorrow", "Call back", "Call it back? No story", "%s went to the river", "and found %u credits!", "%s looked under a bush", "and found a lure!", "%s met %s", "and they shared a snack!", "%s walked through town", "and was given a cookie!", "%s played in a garden", "and found a seed!", "%s splashed in puddles", "and brought home soap!", "%s saw something move", "out on patrol!", "%s climbed a hill", "and found a Lure Mk2!",
    // battle damage that stays
    "Needs the Medbay", "HP healed! The rest costs credits",
    // phase 46: new games, swing to throw, the secret game
    "Merge", "Brick Bash", "Marble Roll", "Loth-cat Run", "Swipe to slide. Same numbers merge!", "Drag or tilt the paddle", "Tilt to roll. Get berries, skip holes", "Tap to jump!", "Swing to throw!", "or tap the screen", "A secret game woke up!", "Tap wake", "Dozes off at", "CARE", "Care pace", "Normal", "Relaxed", "Slow", "Screen-off saver", "SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT", "Stadium", "Tournament", "100 m", "Hurdles", "50 m swim", "Long jump", "High jump", "Weights", "Climbing", "Diving", "Skating", "Torch run", "Trail run", "Too tired to compete", "GOLD!", "SILVER", "BRONZE", "NEW RECORD!", "First gold today: +%u credits", "+%u credits", "Best", "Tournament gold",
    // Mega Evolution

    // swap the companion with a party member
    "SWAP", "Tap again to swap", "Not now: asleep, away or in a ceremony",
    // battery saver
    "Battery saver", "Auto", "Always", "Normal", "Saving", "Critical", "%d%% %d.%02dV  %s",
    // the mine
    "Mine", "TAP THE ROCK!", "Digs left: %u", "Shards %u/10", "Too tired to dig", "No digs left today", "A crystal shard!", "Ten shards: a crystal!", "A fossil! %s egg next",
    // training fruits
    "Power Fruit", "Guard Fruit", "Swift Fruit", "Training +%u", "Already at its best",
    // screen timeout and standby clock
    "Screen off after", "Standby clock", "Never", "GAME MODE", "Classic", "One a day", "A new companion every morning",
    "Changes every", "1 day", "%d days", "A new companion every %d days", "Grows at 14:00, days 1 and 2",
    "Your companion grows with you", "It never changes by itself", "Arrives as an egg at 8:00",
    // painted sceneries, default background, regions
    "HAUNTED HOUSE", "CURSED WOODS", "DREAM WORLD", "ASYLUM", "DARK CIRCUS", "CASTLE", "LAKE CAMP", "SWAMP", "RUINED ABBEY", "GHOST TOWN", "CHRISTMAS EVE", "CHRISTMAS HOME", "DEFAULT BACKGROUND", "SECTORS", "The sectors companions come from",
    // nine more games
    "SLED RUN", "WATERFALL", "RUNNER", "PEEKABOO", "RHYTHM", "KEEPY-UP", "CLEAN UP", "SHIELD", "GEAR SHIFT", "Tilt or drag to dodge", "Hold to stay in the band", "Tap to jump", "Tap the side it peeks from", "Copy the rhythm", "Tap the ball, keep it up", "Rub the mud off", "Turn the shield with a finger", "Shift in the green", "Listen...",
    // Settings > New game
    "NEW GAME", "Erases your companion, party, box,", "Databank, insignia, credits and items.", "Sound, Wi-Fi and photos stay.", "HOLD 3 S TO START OVER", "Erase everything and start over?", "This cannot be undone", "NO, KEEP PLAYING", "YES, ERASE ALL",
    // the playdate: two balls side by side
    "PLAYDATE", "Looking for a friend...", "Open Playdate on the other ball", "With %s", "Friend's ball: on the left", "Friend's ball: on the right", "Your friend went away...", "Can't connect: update both balls", "SWAP SIDES", "Playdate! +15 JOY +5 BOND", "The radio is busy, try again",
    // Settings > Touch (calibration)
    "TOUCH", "Tap anywhere: the cross shows where it lands", "CALIBRATE", "RESET", "Tap the centre of each dot", "Calibrated", "Uneven taps: try again",
    // Settings > Motion (tilt level and sensitivity)
    "MOTION", "Lay the ball flat, then SET LEVEL", "SET LEVEL", "AUTO", "Level saved", "Level: as each game starts", "Not flat: try again", "TILT", "LOW", "NORMAL", "HIGH",
    // StarGotchi first boot: side, then class
    "CHOOSE YOUR SIDE", "LIGHT SIDE", "DARK SIDE", "Jedi, rebels and heroes", "Sith, the Empire and rogues",
    "WHO WILL YOU RAISE?", "CREATURE", "DROID", "RECRUIT",
    "grows up", "gets upgraded", "earns its rank",
    // thread 9: life and activities (side texts, side-only gear, May the 4th, side and droid talk)
    "ACADEMY", "Empire Day! +20", "May the 4th be with you!", "Light side only",
    "Dark side only", "Keep it fed: %u rations", "Reward: its favourite fruit", "Drill it: %u games",
    "Spy hunt: %u steps", "Inspection: get it clean", "Keep it loyal: %u pats", "A combat drill",
    "A pursuit drill", "An armour drill", "Crush it: %u points", "A full scrub-down",
    "Polish its teeth", "Rest before the next order", "Eat from the mess hall", "Take %u holo tickets",
    "Shake down a grab bag", "Pass the affinity exam", "Impress the Senate gala", "Inspect the landing pad",
    "Seize a hyperspace stop", "Drag the lake %u times", "Patrol Scarif beach", "Report to the med droid",
    "Cook for the officers", "Work the moisture farm", "Do %u duties", "Study a Sith holocron",
    "Study at the Academy", "Play for the cantina", "Intercept a holo-message", "Stash credits away",
    "Requisition food", "Haggle with the Jawas", "Fit out the quarters", "Hunt the spy",
    "Supply the garrison", "Catch the deserter", "Undercover in a cantina", "Tax the moisture farm",
    "Wipe the droid's memory", "The officers' banquet", "A gift for the Moff", "Inspect the battle station",
    "Steal a starfighter", "Recover the holocron", "First day at the Academy", "Sweep the landing pad",
    "Comb Scarif beach", "Raid the holo library", "Drag the lake", "Cook for the troops",
    "Eat in the mess", "Jump to a hyperspace stop", "Report to the Medbay", "Wash off the evidence",
    "Play a song as cover", "Run a drill", "Study at the Academy", "Do your duty",
    "Squeeze the Jawas", "Take holo tickets", "March 3000 steps", "The Force is with us today",
    "Let's help someone today!", "Peace is worth fighting for", "Hope is like the sun", "For the Republic!",
    "Spare them. It's the Jedi way", "I feel the power of the dark side", "Fear will keep them in line", "Victory is all that matters",
    "The Empire rewards loyalty", "Let them come. We'll be ready", "Mercy is for the weak", "May the 4th be with you!",
    "A day for the whole galaxy!", "Happy Star Day, pilot!", "Power low... recharge?", "Bweep! Battery at 10 percent",
    "Need fuel cells, please", "My joints are full of sand", "An oil bath, please!", "Squeak... squeak...",
    "Entering sleep mode...", "Low power mode, please", "Shutting down soon...", "Error! Error! Bzzt!",
    "I need the repair bay", "My circuits feel funny",
    "SABER HILT",
  }
};

// Medal names in their three lengths [language][medal].
static const char *const MED_NAME[LANG_COUNT][MED_COUNT] = {
  { "Lv.10", "Lv.25", "Lv.50", "FRUIT", "7 STREAK", "BOND", "TOP FORM", "IN SHAPE" }

};
static const char *const MED_LBL[LANG_COUNT][MED_COUNT] = {
  { "Lv10", "Lv25", "Lv50", "FRUIT", "7DAYS", "BOND", "TOP", "FIT" }

};
static const char *const MED_DSC[LANG_COUNT][MED_COUNT] = {
  { "LEVEL 10", "LEVEL 25", "LEVEL 50", "FRUIT FOUND",
    "7 DAY STREAK", "MAX BOND", "FINAL FORM", "IN SHAPE" }

};

const char *T(StrId id) { return STRINGS[gLang][id]; }
const char *medalName(int i)  { return MED_NAME[gLang][i]; }
const char *medalLabel(int i) { return MED_LBL[gLang][i]; }
const char *medalDesc(int i)  { return MED_DSC[gLang][i]; }

void loadLang() { gLang = LANG_EN; }   // English only: nothing to read
