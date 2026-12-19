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
    "STREAK %u  best %u", "BOND", "BERRY ???", "RED BERRY", "BLUE BERRY", "GREEN BERRY",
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
    "CREDITS", "TODAY'S MISSIONS", "Feed it %u times", "Its favourite berry", "Play %u minigames", "Walk %u steps", "Give it a bath", "Pet it %u times", "A strength game", "A speed game", "A defence game", "Score %u points", "From play today: %u/%u", "All of them: +%u extra", "HOW TO EARN", "Play and care", "+%u per 1000 steps", "First care of the day +%u", "Each mission +%u", "New insignia +%u", "Bedtime, light off +%u", "The shop is coming soon!",
    // shop, bag and hats
    "SHOP", "BAG", "HATS", "CAP", "BOW", "FLOWER", "BEANIE", "PARTY HAT", "STRAW HAT", "WITCH HAT", "SANTA HAT", "TOP HAT", "CROWN", "BUY", "NO", "OWNED", "Not enough credits", "Bought!", "WEARING", "TAKE HAT OFF", "MOVE HAT", "Nothing here yet", "DONE",
    // toys and decorations
    "TOYS", "DECORATION", "OUT", "BEACH BALL", "PLUSH", "RUBBER DUCK", "BLOCKS", "DRUM", "KITE", "PLANT", "FLOWERS", "LAMP", "BED", "GIFT", "PUMPKIN",
    // foods
    "FOOD", "MEALS", "SWEETS", "DRINKS", "MEDICINE", "SANDWICH", "CURRY", "SOUP", "RICE BALL", "CAKE", "COOKIE", "ICE CREAM", "MILK", "JUICE", "None left: try the shop", "x%u",
    // bath and sleep menus
    "WASH", "QUICK WASH", "BUBBLE BATH", "SCRUB", "BRUSH", "Rub the dirt off!", "Squeaky clean!", "You need soap", "Buy a brush first", "SLEEP", "BEDTIME", "30 MIN NAP", "LULLABY", "CARE", "SOAP", "BRUSH",
    // places, garden, seasonal gifts
    "GO OUT", "PARK", "MEDBAY", "GARDEN", "WALK", "GO IN", "BACK", "BACTA", "Free today", "Good as new!", "It found %u credits!", "It found a berry!", "A stray %s says hi!", "What a nice walk", "Too tired", "PLANT", "HARVEST", "Buy some seeds", "Growing... %u%%", "SEED", "You picked: %s", "A Halloween gift!", "A Christmas gift!", "Happy New Year!", "A Valentine gift!",
    // capsules, scenery, trophies, teeth, school, quiz, parents, talk
    "SCENERY", "MEADOW", "BEACH", "FOREST", "VOLCANO", "MOUNTAIN", "SNOW", "GRAVEYARD", "TROPHIES", "New trophy! +10", "100 meals", "50 games", "30 baths", "25 walks", "5 harvests", "1000 credits", "5 hats", "6 decorations", "7-day streak", "Level 20", "10 study times", "14 brushings", "Perfect quiz", "10 capsules", "CAPSULE", "%u left today", "You got: %s!", "2 soaps!", "2 seeds!", "%u credits!", "Come back tomorrow", "BRUSH TEETH", "Sparkly teeth!", "Already brushed twice today", "Tap to brush", "SCHOOL", "STUDY", "MATH", "How long?", "%u min", "Studying...", "Great work! +%u", "Great work!", "STOP", "%u out of 10!", "PARENTS", "Bedtime", "Games a day", "OFF", "Tap to change", "It's bedtime", "Enough games for today", "I'm hungry!", "I need a bath", "I'm sleepy...", "I don't feel well...", "Let's play!", "It's raining!", "It's snowing!", "The garden is ready!", "I love you!", "What a great day!", "Shall we study?",
    // adventures, lake, kitchen, chores, piggy bank, diary, alarm
    "BERRY PIE", "STEW", "PARFAIT", "LAKE", "HYPERSPACE", "KITCHEN", "FISH", "Waiting...", "A bite! Tap now!", "Too soon...", "It got away...", "You caught: %s", "an old boot", "a shell", "a pearl", "Prizes left today: %u", "Just for fun now", "TATOOINE RUN", "NABOO RUN", "HOTH RUN", "MUSTAFAR RUN", "OPEN", "%u steps to go", "A cargo pod! %u credits", "It found: %s", "Route done! +10", "Walk to make the jump!", "Missing ingredients", "Tap to stir!", "Ready: %s!", "CHORES", "PIGGY BANK", "DIARY", "Make the bed", "Do homework", "Tidy the room", "Help at home", "Read a little", "Brush my teeth", "Thank you! +4", "Saved", "TAKE OUT", "+%u in %u days", "Save and earn interest every week", "Today", "Yesterday", "Ate %u times", "Played %u games", "Had %u baths", "Went for %u walks", "Went fishing %u times", "Studied %u times", "You did %u chores", "Earned %u credits", "We cooked together", "We jumped to hyperspace", "Won a trophy!", "A rare capsule!", "A quiet day", "ALARM", "ON", "Good morning!", "Tap to stop", "Time for bed!", "20 fish", "First route", "MEDBAY",
    // phase 12 games
    "MEMORY", "SIMON SAYS", "FLAPPY FLIGHT", "TILT MAZE", "Find the pairs", "Repeat the sequence", "Watch...", "Tap to fly", "Tilt the ball or drag",
    // phase 13: hats and the room
    "CHEF HAT", "PIRATE HAT", "CAT EARS", "BUNNY EARS", "HEADPHONES", "GRAD CAP", "FLOWER CROWN", "HARD HAT", "BERET", "VIKING HELMET", "FURNITURE", "MY ROOM", "WINDOW", "CLOCK", "PAINTING", "SHELF", "SOFA", "TV", "AQUARIUM", "BOOKCASE", "FIREPLACE", "RUG", "BLUE WALLPAPER", "PINK WALLPAPER", "MINT WALLPAPER",
    // phase 14
    "I want %s!", "I want to play!", "Let's go to the park!", "I want a bath!", "Let's go fishing!", "Pet me!", "Wish granted! +5", "Feels lonely", "Having a great day!", "I missed you...", "Happy birthday! +20", "%u months old!", "An Easter egg! +5", "Summer festival: a free ice cream!", "Personality: %s", "playful", "lazy", "a big eater", "shy",
    // phase 15
    "GAMES", "BRAIN", "ARCADE", "BALLOON POP", "SHAKE RACE", "CATCH", "BALANCE", "AFFINITY QUIZ", "SLIDE PUZZLE", "BUBBLES", "DRAWING", "Pop balloons, not bombs", "Shake the ball or tap fast", "Catch them, dodge droids", "Tilt, or touch a side", "How effective is it?", "Put 1 to 8 in order", "Tap groups of one colour", "DONE",
    // phase 16
    "OUTFITS", "SUNGLASSES", "STAR GLASSES", "HEART GLASSES", "MONOCLE", "SCARF", "BOW TIE", "MEDAL", "BANDANA", "CAPE", "BACKPACK", "ANGEL WINGS", "BAT WINGS", "Looking great!",
    // phase 17
    "BEACH", "LIBRARY", "MUSIC HALL", "CONTEST", "ARCADE", "JOBS", "CASTLE", "A shell! +1", "No more shells today", "A sandcastle!", "Already built one today", "READ", "Enough reading today", "Enough music today", "BATTLE", "VICTORY", "LULLABY", "ENTER", "Come back next week", "No ribbon this time... +2", "Bronze ribbon! +5", "Silver ribbon! +10", "Gold ribbon! +20", "Outfit, bond and joy count", "CAFE", "FLOWER SHOP", "POST OFFICE", "3 h   +15", "It's at work", "Back at %u:%02u", "Home from work! +15", "More work tomorrow", "MAIL", "No letters", "The quartermaster: 5 credits for you.", "A trader: a free cookie for you!", "A farmer: a seed for your garden.", "A droid: beep boop! (a soap)", "Grandma: 8 credits for your savings.", "A friend: I miss you, let's play!",
    // phase 19
    "QUEST", "A lost helmet", "A trader's lunch", "A lost egg", "A song for the cantina", "Search the park", "Search the beach", "Ask at the library", "Catch something at the lake", "Cook a dish", "Eat something home-made", "Reach a hyperspace stop", "Visit the Medbay", "Have a bath", "Play a song", "Play a game", "Study at school", "The next step tomorrow", "Quest complete! A new hat", "Trick or treat! A cookie", "A free hot cocoa!", "One year together! +50",
    // the photo album
    "ALBUM", "No photos yet", "Photo saved to the album!", "PHOTO",
    // the Nursery
    "CREATURE PENS", "A day together: 40 credits", "LEAVE TWO", "Pick two friends", "PAY 40", "That one can't go", "See you tomorrow!", "Come back next week", "Ready in", "TAKE EGG", "An egg! It will be your next", "Your next egg", "GIVE BACK", "Tap again to give it back", "Their egg is at home now", "From the pens",
    // Wi-Fi
    "No Wi-Fi yet: set it up on the install page", "Wi-Fi: connecting...", "Clock set by Wi-Fi", "Wi-Fi: could not connect",
    // snow from New York
    "It's snowing in New York!", "Look, snow from New York!", "Snow from New York: ON", "Snow from New York: OFF",
    // restful nights
    "Sleeping: its needs are resting",
    // the try-on mirror
    "TRY ON", "How do I look?",
    // the arcade
    "PRIZES", "RECORDS", "Tickets", "You won it!", "Not enough tickets", "ARCADE CAP", "STAR VISOR", "ARCADE CABINET", "WEEK", "BEST", "Bronze insignia!", "Silver insignia!", "Gold insignia!",
    // arcade trophies
    "10 gold insignia", "All 3 arcade prizes",
    // what it says
    "I'm hungry!", "My tummy is rumbling!", "Can we eat something?", "A berry, please!", "Something smells yummy...", "I need a snack!",
    "I need a bath!", "Can we have a bath?", "I'm all muddy...", "Bubbles, please!", "I want to smell nice", "Yawn... so sleepy.",
    "A little nap?", "My eyes are closing", "I'm a bit tired", "Will you tuck me in?", "I don't feel well...", "My tummy hurts",
    "Achoo! Achoo!", "Can we go to the Medbay?", "Some medicine, please", "I missed you!", "Will you play with me?", "I was all alone...",
    "Don't go away!", "Can I have a cuddle?", "I'm so bored...", "Let's play a game!", "Let's go to the park!", "Let's do something fun",
    "Race you!", "What a lovely day!", "I'm so happy!", "I'm glad you're here", "Look what I can do!", "Today I'll be brave",
    "La la la!", "We make a great team!", "I want to learn something", "I like our home", "What shall we do today?", "Tell me a story!",
    "I'm ready for anything!", "I love you lots!", "You're my best friend", "Best friends forever!", "You take good care of me", "A giant hug!",
    "Thank you for everything", "Everything's better with you", "You're special", "Good morning!", "Did you sleep well?", "Breakfast time!",
    "A brand new day!", "Time to brush our teeth!", "Good afternoon!", "How was your day?", "Snack time!", "Did you do your homework?",
    "Good evening!", "It's nearly bedtime", "What's for dinner?", "Look, the stars are out", "It was a good day", "Sweet dreams...",
    "It's very late!", "The moon is pretty", "What a sunny day!", "The sun feels nice", "Shall we play outside?", "Blue sky!",
    "So many clouds...", "That cloud looks like a ship", "It's cloudy today", "It's raining!", "Pitter patter...", "Puddle jumping?",
    "Don't forget an umbrella", "Thunder! Stay close to me", "What a storm!", "I saw lightning!", "I can't see a thing!", "It's foggy today",
    "How mysterious...", "It's snowing!", "Let's build a snowman!", "Snowflakes!", "Snowball fight!", "Snow all the way from New York!",
    "It's cold in New York!", "It's so hot!", "An ice cream, please!", "I need cold water", "Brr, it's cold!", "I need a scarf",
    "Hot cocoa?", "The garden is ready to pick!", "Something yummy grew!", "Let's go harvest!", "Shall we study a bit?", "I love numbers",
    "Let's do the quiz!", "Let's go to the arcade!", "I want more tickets!", "Shall we beat a record?", "I want a gold insignia!", "An egg is waiting at the pens!",
    "What will hatch?", "A letter came for us!", "Shall we read the mail?", "Shall we continue our quest?", "One more quest step today!", "I worked hard today!",
    "I earned credits for us", "It's our birthday month!", "Is there cake?", "Thanks for another month together", "Trick or treat!", "Boo! Did I scare you?",
    "I love pumpkins", "Happy holidays!", "Will there be presents?", "I love the lights", "Let's hunt for eggs!", "A colourful egg!",
    "Let's go to the beach!", "Hooray for summer!", "I'll always be with you", "I trust you", "Together we're strong", "You're the best pilot",
    "I feel like I'm about to change...", "Something is happening to me!",
    // phase 31
    "A bubble bath", "Brush its teeth", "A nap or a lullaby", "Eat a home-cooked dish", "Win %u tickets", "Spin the capsule", "Play the affinity quiz", "Enter the contest", "A walk in the park", "Reach a hyperspace stop", "Fish %u times", "Play at the beach", "Visit the Medbay", "Cook a dish", "Plant or harvest", "Do %u chores", "Read a book", "Study for a while", "Play a song", "Open a letter", "Save in the piggy bank", "Buy some food", "Buy something", "Decorate its home", "Help with a chore", "Buy at the shop", "Win arcade tickets", "Walk 3000 steps", "The farmer's garden", "A droid's headache", "A big nap", "A birthday party", "A beach day", "It wants to fly", "A night under two moons", "First day at the academy",
    // phase 32
    "Sweep the poop", "Nothing to sweep", "Sweep the poop too!", "+%u clean", "All swept!",
    // phase 32b
    "All swept! +%u clean",
    // phase 33
    "Delete this photo?", "DELETE", "DELETE ALL", "Delete all but the favourites?", "Photo deleted", "You already have %u favourites",
    // phase 34
    "%s challenges you!", "Insignia %u of 8", "Elite %u of 4", "The final: the sector boss", "FIGHT!", "LATER",
    // phase 35
    "STEPS", "Today", "Last 7 days", "Steps to reach the boss", "Hyperspace route", "Total: %u steps", "Ready! Let's fight!", "MTWTFSS", "Every boss beaten!",
    // phase 36
    "Steps done! The challenge comes in %u days", "Steps done! The challenge comes tomorrow",
    // phase 36
    "Challenge in %u days", "Challenge tomorrow",
    // phase 40
    "%s! +%u credits", "Next prize at %u steps",
    // phase 43
    "2500 steps! A snack", "5000 steps! A great walk", "10000 steps! Stronger", "Beginner", "Stroller", "Walker", "Hiker", "Trekker", "Route Guide", "Globetrotter", "Trail Ace", "Legend",
    // phase 44
    "Patrol", "RECRUIT", "Recruit Kit I", "Recruit Kit II", "Recruit Kit III", "Contact: %s!", "%s joined the squad!", "It went to the box.", "%s broke free!", "Squad and box are full", "No recruit items: try the shop", "Salvage: a recruit item!", "The scanner picks something up!", "Walk %u more steps", "It's asleep right now", "Nothing on the scanner", "Use them on a Patrol",
    // phase 45
    "Supply run", "On a supply run", "Back home!", "%s left on a supply run!", "No more runs today", "Too late: try tomorrow", "Recall", "Recall it? No story", "%s flew to Mos Eisley", "and earned %u credits!", "%s searched a wreck", "and found a recruit item!", "%s met %s", "and they shared a ration!", "%s stopped at a cantina", "and was given a cookie!", "%s helped a moisture farmer", "and was paid in seeds!", "%s flew through a nebula", "and brought home soap!", "%s picked up a signal", "a new Patrol contact!", "%s traded with Jawas", "and got a Recruit Kit II!",
    // battle damage that stays
    "Needs the Medbay", "HP healed! The rest costs credits",
    // phase 46: new games, swing to throw, the secret game
    "Merge", "Brick Bash", "Marble Roll", "Loth-cat Run", "Swipe to slide. Same numbers merge!", "Drag or tilt the paddle", "Tilt to roll. Get berries, skip holes", "Tap to jump!", "Swing to send!", "or tap the screen", "A secret game woke up!", "Tap wake", "Dozes off at", "CARE", "Care pace", "Normal", "Relaxed", "Slow", "Screen-off saver", "SUN", "MON", "TUE", "WED", "THU", "FRI", "SAT", "Stadium", "Tournament", "100 m", "Hurdles", "50 m swim", "Long jump", "High jump", "Weights", "Climbing", "Diving", "Skating", "Torch run", "Trail run", "Too tired to compete", "GOLD!", "SILVER", "BRONZE", "NEW RECORD!", "First gold today: +%u credits", "+%u credits", "Best", "Tournament gold",
    // Mega Evolution

    // swap the companion with a party member
    "SWAP", "Tap again to swap", "Not now: asleep, away or in a ceremony",
    // battery saver
    "Battery saver", "Auto", "Always", "Normal", "Saving", "Critical", "%d%% %d.%02dV  %s",
    // the mine
    "Kessel", "TAP THE ROCK!", "Digs left: %u", "Kyber %u/10", "Too tired to dig", "No digs left today", "A kyber shard!", "Ten shards: a kyber crystal!", "An ancient egg! %s next",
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
    // thread 6: care, the Medbay and the pens by class (classtext.h picks the variant)
    "Charging...", "Rations down!", "POWER", "RATIONS", "Low on power!", "Needs oil!", "Needs a shower!", "CHARGE", "RATIONS", "OIL BATH", "SHOWER", "QUICK OIL", "QUICK RINSE", "OIL SOAK", "HOT SHOWER", "REPAIR", "MEDITATE", "SHUT DOWN", "MEDITATE", "Oiled up!", "Fresh and clean!", "REPAIR BAY", "Needs the repair bay", "REPAIR", "Fully repaired!", "DROID WORKSHOP",
    // thread 6: Patrol, recruit items (one stock per tier, named by the contact class)
    "Womp Jerky", "Nerf Steak", "Krayt Pearl", "Scrap Bolt", "Restraining Bolt", "Master Bolt", "Credit Chit", "Holo-Invite", "Holocron Invite", "Distress call: %s!", "Target acquired: %s!", "%s is safe with you!", "%s is captured!", "Scanning...", "LET GO", "You let it go", "Alignment %+d",
    // thread 6: the alignment page, the quest choice, the GEAR card page, Kessel
    "ALIGNMENT", "SITH", "DARK", "GRAY", "LIGHT", "JEDI", "Patrols, quests, care and bosses move it", "Recruits grow Light or Dark from it", "SPARE", "STRIKE", "The end: spare or strike?", "GEAR", "SPARE PARTS", "FITTED", "Tap a part to fit it", "Wrong part for this droid", "Part fitted!", "No parts: dig on Kessel", "KYBER CRYSTAL", "Crystals %u  Shards %u/10", "Tap a colour to use a crystal", "Saber colour set! ATK up", "Saber colour set!", "Your alignment forbids it", "No crystals: dig on Kessel", "Parts and kyber are for droids and recruits", "BLUE", "GREEN", "YELLOW", "PURPLE", "RED", "Spare part: %s", "Saber: %s",
    // thread 6: the pens tile on the map (round bezel: short)
    "PENS", "WORKSHOP",
  }
};

// Medal names in their three lengths [language][medal].
static const char *const MED_NAME[LANG_COUNT][MED_COUNT] = {
  { "Lv.10", "Lv.25", "Lv.50", "BERRY", "7 STREAK", "BOND", "TOP FORM", "IN SHAPE" }

};
static const char *const MED_LBL[LANG_COUNT][MED_COUNT] = {
  { "Lv10", "Lv25", "Lv50", "BERRY", "7DAYS", "BOND", "TOP", "FIT" }

};
static const char *const MED_DSC[LANG_COUNT][MED_COUNT] = {
  { "LEVEL 10", "LEVEL 25", "LEVEL 50", "BERRY FOUND",
    "7 DAY STREAK", "MAX BOND", "FINAL FORM", "IN SHAPE" }

};

const char *T(StrId id) { return STRINGS[gLang][id]; }
const char *medalName(int i)  { return MED_NAME[gLang][i]; }
const char *medalLabel(int i) { return MED_LBL[gLang][i]; }
const char *medalDesc(int i)  { return MED_DSC[gLang][i]; }

void loadLang() { gLang = LANG_EN; }   // English only: nothing to read
