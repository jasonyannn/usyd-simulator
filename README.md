# USYD Simulator

A free-roam browser game of the University of Sydney Camperdown campus. Unofficial, not endorsed by the University of Sydney.

Open index.html in a browser, or deploy the folder as a static site (no build step). Keep the assets folder next to index.html: it holds the map, characters, lectures and club list.

When you create your student, drag the scene (or use the arrow keys or the two buttons) to turn them around, and set their height, weight and shoes.

Press C (or tap Sit) to sit on any chair or bench, or next to someone.

Press B for a bike or H to whistle for the horse. Hold Shift to gallop. The horse waits where you hop off.

Jump at a car, or press E beside one that has stopped, to climb onto it. It carries you along when it drives off. Buses are too tall to jump onto, so use E.

Press P to take out your phone. The Camera tab takes selfies.

The clubs and societies fair runs 9 am to 5 pm in game time. All 305 clubs on the University of Sydney Union's list (https://usu.edu.au/clubs-societies/, read 30 December 2026) have a stall: Academic and Professional clubs along Eastern Avenue, the rest on the lawn beside the Quad. The Clubs tab on the phone searches them and shows the way. Names and categories are the USU's and live in assets/clubs.js; the short descriptions, what people say and the activities were written for the game. Not endorsed by the USU or the clubs.

While the stalls are open, club members staff them and walk around nearby with brochures or talk to visitors. Take a brochure to join the club or to be shown its stall.

On Tuesdays, Thursdays and Fridays from 10:30 am to 5:30 pm, graduates in gowns take photos with their families and friends around the Quad. Offer to take one and it is saved to your phone's Camera tab. Those days and times are made up.

Doors open by themselves: walk up and keep walking. They stay shut outside opening hours.

The Wentworth Building has five levels, joined by stairs and lifts: 1 shops, SRC and Honi Soit; 2 food court and Hermann's Bar; 3 health services and Laneway; 4 International Student Lounge, Game Square and USU Hub; 5 Centre for English Teaching. Room positions follow the University's public campus map (https://maps.sydney.edu.au), redrawn and simplified by hand. Menus, prices and what staff say are made up. Hermann's beer garden is on the lawn at City Road and Butlin Avenue.

Hermann's Bar has live jazz Tuesday to Friday, with a different band at noon, 3 pm and 6 pm, and a student practising the piano at other times. Ask for a song from in front of the stage. If you jump up there with them, they tell you off, then push you off. The bands are made up.

In the International Student Lounge, the Mahjong Society plays on Monday and Friday from 12 to 3 pm and Wednesday from 3 to 6 pm, and SUAnime has a screening on Tuesday and Friday from 4 to 7 pm and Thursday from 1 to 4 pm. Those times and the shows on the screen are made up.

Students come from Chinese, Australian, Indian, Korean, Vietnamese and mixed backgrounds. Mandarin, Hindi, Korean and Vietnamese lines have English subtitles.

The map covers the whole Camperdown and Darlington campus, the streets around it and Redfern Station. Buildings, roads, paths, crossings, railway tracks and platforms sit where OpenStreetMap has them (downloaded 31 December 2026). OpenStreetMap does not give a height for every building, so many are estimated. Few buildings are mapped in Forest Lodge, so it looks emptier than it is. The data lives in assets/map.js; tools/map/README.md explains how to rebuild it.

To walk to Redfern Station, open the phone's Map tab and choose Walk to Redfern Station, then follow the pink arrows (about 1 km from Eastern Avenue). Every other waypoint shows the same arrows, and a line on the maps.

The trees are real ones: about 5,300 trees of 200 named kinds, each at its mapped spot. Street and park trees, with their species, height and width, come from the City of Sydney's tree records and Register of Significant Trees (https://data.cityofsydney.nsw.gov.au, CC BY 4.0). Those records leave out most campus trees, so campus trees stand where OpenStreetMap has them, and their species follow the University's Grounds Conservation Plan of 2002 (https://www.sydney.edu.au/dam/corporate/documents/about-us/campuses/grounds-conservation-plan.pdf), which describes the planting road by road. Those species and sizes are estimates, and some trees have changed since 2002. The kinds share 14 tree shapes, such as fig, plane, brush box, gum, jacaranda and paperbark. Jacarandas are always in flower.

Paths are drawn as asphalt, concrete, paving, brick or gravel where OpenStreetMap records it. Where it does not, the surface is a guess: asphalt beside back streets, pavers along main streets and concrete elsewhere. Crossings follow their mapped line and markings, with yellow studs where they are recorded. The data lives in assets/streets.js.

Redfern Station has all 12 platforms: 1 to 10 in the open and 11 and 12 underground. Go in from Lawson Street, Gibbons Street, Little Eveleigh Street or Marian Street. Stairs, escalators and lifts go down to the platforms. Trains stop, open their doors and leave; walk up to an open door to take a day trip to the city, the beaches or the west. Bikes and horses stay outside. The layout follows OpenStreetMap, and the look follows descriptions of the station and its 2023 southern concourse by the architects DesignInc (https://www.designinc.com.au/project/redfern-station-upgrade), Transport for NSW (https://www.transport.nsw.gov.au/projects/current-projects/redfern-station-upgrade-new-southern-concourse) and Wikipedia (https://en.wikipedia.org/wiki/Redfern_railway_station). Heights and building details are estimated. Timetables, fares, trips, announcements and which line uses which platform are made up or simplified. Not affiliated with Transport for NSW or Sydney Trains.

Finish a snack and you hold the wrapper until you find a bin. Bins show on the minimap while you carry rubbish.

Street lamps, light poles, Smartpoles and litter bins: City of Sydney open data (https://data.cityofsydney.nsw.gov.au, CC BY 4.0) and OpenStreetMap. The lamp shapes are drawn for the game. Benches and drinking taps: OpenStreetMap. Few campus lamps are mapped, and City Road's are in neither source, so those are estimated, along with ten bins near building doors.

After dark the street lamps light the ground, walls and people around them, and the two nearest ones cast shadows. Headlights light up whatever is in front of a car. Some evenings bring light rain, and wet roads and paths mirror the lamps and buildings. Settings has a Weather choice (changing, clear or light rain). The Low graphics setting leaves out the bloom and reflections, and the game drops them by itself on a slow machine. Eastern Avenue's lamps are estimated.

Map data (c) OpenStreetMap contributors (ODbL). The roads, the crossings and the City Road footbridge come from the same data. NPC voices made with Kokoro (Apache-2.0), except the Australian ones (voices/au_*.mp3), which were generated with ElevenLabs, the Korean, musician, mahjong, SUAnime, club member and most graduation ones (ko_, mu_, mj_, an_, cl_, gr_, fa_, fi_, fz_, fk_), made with Qwen3-TTS (Apache-2.0), and the Vietnamese ones (vi_, fv_), made with VieNeu-TTS v3 Turbo (Apache-2.0).

The jazz in assets/music was arranged for this game. Eight tunes are originals. The others are traditional: When the Saints Go Marching In, Greensleeves, Auld Lang Syne, Scarborough Fair and Sakura. It was recorded with the MuseScore_General SoundFont (MIT; notices in assets/music/SOUNDFONT-LICENSE.md).

The logo and tab icons in assets/icons were drawn for this game and do not use the University's crest.

Characters are adapted from pixiv's VRoid sample models (CC0, https://opengameart.org/content/vroid-studio-cc0-models). To rebuild them, see tools/README.md.

The North Face, Gucci, Louis Vuitton and Balenciaga names, and The North Face logo, are trademarks of their owners. This project is not affiliated with or endorsed by any of them. The shoes are drawn for this game and carry no brand logos.
