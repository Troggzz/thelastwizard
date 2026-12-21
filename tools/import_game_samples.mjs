// Export only the gameplay subset from the supplied offline GestureKit bundle.
import {cards} from '../../GestureKit/gesture-library/09-extended-158/cards.js';
import {readFileSync,writeFileSync} from 'node:fs';
const bindings=JSON.parse(readFileSync(new URL('../../GestureKit/bindings.json',import.meta.url)));
const card=id=>cards.find(c=>c.id===id);
const paths={O:card('O').path}, poses={};
for (const preset of Object.values(bindings.presets)) {
  for(const id of Object.keys(preset.strokes)) paths[id==='W'?'DOUBLE_V':id]=card(id).path;
  for(const id of [...Object.keys(bindings.right),...Object.keys(bindings.left),'open','fist',preset.energy]) poses[id]=card(id).frames[0][1][0];
}
writeFileSync(new URL('../gesture-kit/gesture_kit/game_samples.json',import.meta.url),JSON.stringify({paths,poses,bindings}));
