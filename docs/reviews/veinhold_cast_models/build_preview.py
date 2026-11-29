"""Technical model export and comparison layout; does not draw character art."""
from hashlib import sha256
import json
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[3]
SOURCE = ROOT/'assets/source/cinematics/fire_veinhold/cast_model_review'
OUT = Path(__file__).resolve().parent
REFERENCE = ROOT/'assets/story/ice_reaper_rescue/actors/lucan/ready_side_01.png'
LUCAN_SHA = 'a3b0fc5206c484418acde4fb4d1fe47eaf86bcde86936db8eb8bbc3338c10c1a'


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    assert digest(REFERENCE) == LUCAN_SHA, 'Approved Lucan reference changed'
    master = Image.open(SOURCE/'models_master.png').convert('RGBA')
    frames = {};registrations = []
    for index, (actor, height) in enumerate((('iselin',74),('crown_soldier',78))):
        source_path = SOURCE/('iselin_torso_turn_master.png' if actor == 'iselin' else 'models_master.png')
        actor_master = Image.open(source_path).convert('RGBA')
        cell = (round(index*actor_master.width/2),0,round((index+1)*actor_master.width/2),actor_master.height)
        source = actor_master.crop(cell)
        source.putalpha(source.getchannel('A').point(lambda alpha:255 if alpha>=128 else 0))
        box = source.getchannel('A').getbbox()
        assert box is not None and source.getchannel('A').getextrema() == (0,255)
        whole = source.crop(box)
        scale = height/whole.height
        sampled = whole.resize((round(whole.width*scale),height),Image.Resampling.NEAREST)
        frame = Image.new('RGBA',(128,128))
        origin = (round(64-sampled.width/2),116-height)
        frame.alpha_composite(sampled,origin)
        assert frame.getchannel('A').getbbox()[3] == 116
        assert sampled.width < 112
        target = OUT/'exports'/f'{actor}_model.png'
        target.parent.mkdir(parents=True,exist_ok=True);frame.save(target)
        frames[actor] = frame
        registrations.append({'actor':actor,'source_master':source_path.relative_to(ROOT).as_posix(),
            'source_sha256':digest(source_path),'source_cell':list(cell),'source_alpha_bounds':list(box),
            'uniform_scale':scale,'sampled_size':list(sampled.size),'canvas':[128,128],
            'anchor':[64,116],'origin':list(origin),'standing_height':height,
            'output':target.relative_to(ROOT).as_posix(),'sha256':digest(target)})
    frames['lucan'] = Image.open(REFERENCE).convert('RGBA')
    width,height = 1200,640
    board = Image.new('RGB',(width,height),'#172638');pen = ImageDraw.Draw(board)
    font = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    title = ImageFont.truetype(font,28);names = ImageFont.truetype(font,25)
    small = ImageFont.truetype(font,17);subtitle = ImageFont.truetype(font,19)
    pen.text((width/2,35),'CINEMATIC CHARACTER MODEL REVIEW',font=title,fill='#ecf1f7',anchor='mt')
    pen.text((width/2,83),'4× nearest-neighbor preview • existing Lucan reference',font=subtitle,fill='#b4c5d6',anchor='mt')
    pen.line((60,470,1140,470),fill='#43566a',width=1)
    for actor,x,label,caption in (
        ('iselin',200,'Iselin','Approved standing model'),
        ('lucan',600,'Lucan','Existing Ice Reaper sprite'),
        ('crown_soldier',1000,'Crown soldier','Approved standing model')):
        image = frames[actor].resize((512,512),Image.Resampling.NEAREST)
        board.paste(image,(x-256,470-116*4),image)
        pen.text((x,505),label,font=names,fill='#f0f3f8',anchor='mt')
        pen.text((x,546),caption,font=small,fill='#b4c5d6',anchor='mt')
    pen.text((width/2,601),'Approved visual direction • live integration pending',font=small,fill='#b4c5d6',anchor='mt')
    board.save(OUT/'models_beside_lucan.png')
    refs = [REFERENCE, SOURCE/'lucan_reference_nearest_4x.png',
            ROOT/'assets/portraits/eldenmere/iselin_neutral.png',
            ROOT/'assets/characters/iselin/cinematic/ground/gate_stand_left.png',
            ROOT/'assets/story/fire_veinhold_opening/shot07/characters/crown_soldier/frame_00.png']
    record = {'status':'user-approved character visual direction, including Iselin torso correction; live integration pending',
        'generation_id':'exec-7bc98346-ce9e-42ad-b433-e299c3506bcc',
        'raw_master':(SOURCE/'models_master.png').relative_to(ROOT).as_posix(),
        'raw_sha256':digest(SOURCE/'models_master.png'),
        'prompt':(SOURCE/'models_prompt.txt').relative_to(ROOT).as_posix(),
        'prompt_sha256':digest(SOURCE/'models_prompt.txt'),
        'reference_sha256':{p.relative_to(ROOT).as_posix():digest(p) for p in refs},
        'revisions':[{'actor':'iselin','generation_id':'exec-c81f453b-7094-4de4-a6b5-e0cf20e8d5f1',
            'source':'iselin_torso_turn_master.png','source_sha256':digest(SOURCE/'iselin_torso_turn_master.png'),
            'prompt':'iselin_torso_turn_prompt.txt','prompt_sha256':digest(SOURCE/'iselin_torso_turn_prompt.txt'),
            'input_sha256':digest(SOURCE/'models_master.png'),
            'change':'Turn shoulders, chest, coat fastenings and belt toward anatomical right / screen left to match head, pelvis and feet. Soldier is still exported from the original master.'}],
        'construction':'New complete ImageGen-authored figures. Technical cell extraction, alpha threshold128, single uniform standing-model sampling, canvas translation and layout only. Lucan original RGBA pixels unchanged. No anatomy generation in code, part warping or per-limb changes.',
        'registration':registrations,
        'preview':{'file':'models_beside_lucan.png','enlargement':4,'sampling':'nearest','ground_line':470}}
    (OUT/'provenance.json').write_text(json.dumps(record,indent=2)+'\n')
    assert digest(REFERENCE) == LUCAN_SHA
    print('Candidate models exported; unchanged Lucan reference included at4× nearest scale.')
    print('Source dimensions:',master.size)
    for actor,image in frames.items():
        print(actor,image.getchannel('A').point(lambda v:255 if v>=128 else 0).getbbox())


if __name__=='__main__':main()
