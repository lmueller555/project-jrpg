"""Frozen evidence must identify the actual source, raw render and retained media."""
from pathlib import Path
import contextlib,hashlib,io,json,math,os,tempfile,unittest
from unittest.mock import patch
from tools import fire_veinhold_island_assets as assets
from tools import review_fire_veinhold_main_island as review
from PIL import Image

class MainIslandReviewTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.folder=Path(self.tmp.name);image=self.folder/'saved_scene_view_01_wnw_moonlit.png';image.write_bytes(b'actual retained capture')
        self.raw={'candidate_id':'island-test','blend_sha256':'blend-test','rendered_files':{'view_01_wnw_moonlit.png':'raw-test'}}
        self.reproduction={'candidate_id':'island-test','blend_sha256':'blend-test','render':image.name,'render_sha256':assets.sha(image),'reference_raw_sha256':'raw-test','pass':True,'RGB_exact':True}
        self.write_reports()
    def write_reports(self):
        (self.folder/'raw_proof_report.json').write_text(json.dumps(self.raw));(self.folder/'saved_scene_reproduction.json').write_text(json.dumps(self.reproduction))
    def test_correct_retained_binding_passes(self):assets.reproduction_check(self.folder)
    def test_stale_retained_image_cannot_pass_its_report(self):
        (self.folder/self.reproduction['render']).write_bytes(b'old picture')
        with self.assertRaisesRegex(AssertionError,'contradicts'):assets.reproduction_check(self.folder)
    def test_different_raw_proof_cannot_be_substituted(self):
        self.reproduction['reference_raw_sha256']='other-raw';self.write_reports()
        with self.assertRaisesRegex(AssertionError,'different raw proof'):assets.reproduction_check(self.folder)
    def test_other_candidate_or_blend_cannot_be_substituted(self):
        for field in ['candidate_id','blend_sha256']:
            with self.subTest(field=field):
                original=self.reproduction[field];self.reproduction[field]='other';self.write_reports()
                with self.assertRaises(AssertionError):assets.reproduction_check(self.folder)
                self.reproduction[field]=original
    def test_render_path_is_confined_to_its_packet(self):
        self.reproduction['render']='../outside.png';self.write_reports()
        with self.assertRaises(AssertionError):assets.reproduction_check(self.folder)
    def fixture_gate(self,scores,*,technical=False,coverage_extra=False,mode_change=False):
        paths=[self.folder/'raw_proof_report.json',self.folder/'saved_scene_reproduction.json',self.folder/self.reproduction['render']]
        frozen={'candidate_id':'island-test','creator_id':'author','base_commit':'fixture-base','changed_paths':[p.name for p in paths],'deleted_paths':[],'files':[{'path':p.name,'sha256':assets.sha(p),'git_mode':review.git_mode(p),'link_target':None} for p in paths]}
        freeze_path=self.folder/'freeze.json';freeze_path.write_text(json.dumps(frozen));digest=assets.sha(freeze_path)
        for i,points in enumerate(scores,1):
            data={'candidate_id':'island-test','reviewer_id':'reviewer-'+str(i),'frozen_manifest_sha256':digest,'scores':points,'total':sum(points.values()),'decision':'PASS','blockers':[]};(self.folder/f'reviewer_{i}.json').write_text(json.dumps(data))
        actual=set(frozen['changed_paths'])
        if coverage_extra:
            (self.folder/'unreviewed.py').write_text('unreviewed change');actual.add('unreviewed.py')
        if mode_change:
            path=paths[0];path.chmod(path.stat().st_mode|0o111)
        with patch.object(review,'ROOT',self.folder),patch.object(review,'REVIEW',self.folder),contextlib.redirect_stdout(io.StringIO()):
            if technical:
                # A missing-packet fixture must not read the production bank
                # or its historical source freeze before reaching our fixture.
                with patch.object(review,'BANK',self.folder/'missing_bank'):return review.gate()
            if coverage_extra or mode_change:
                with patch.object(review,'validate_technical_packet',return_value=None),patch.object(review,'current_changed_paths',return_value=actual):return review.gate()
            return {'pass':True,'reviews':review.validate_review_reports(frozen,digest,self.folder)}
    def test_three_94_point_reports_pass_new_policy(self):
        points={'silhouette':29,'forms':24,'materials':18,'lighting':14,'detail':9}
        self.assertTrue(self.fixture_gate([points]*3)['pass'])
    def test_passing_scores_cannot_bypass_an_incomplete_technical_packet(self):
        points={'silhouette':29,'forms':24,'materials':18,'lighting':14,'detail':9}
        with self.assertRaises(FileNotFoundError):self.fixture_gate([points]*3,technical=True)
    def test_three_passes_cannot_cover_a_new_file_added_after_freeze(self):
        points={'silhouette':29,'forms':24,'materials':18,'lighting':14,'detail':9}
        with self.assertRaisesRegex(AssertionError,'Unreviewed PR files'):self.fixture_gate([points]*3,coverage_extra=True)
    @unittest.skipUnless(os.name=='posix','Executable mode bits require a POSIX filesystem')
    def test_identical_bytes_with_changed_git_mode_require_fresh_review(self):
        points={'silhouette':29,'forms':24,'materials':18,'lighting':14,'detail':9}
        with self.assertRaisesRegex(AssertionError,'Frozen Git mode'):self.fixture_gate([points]*3,mode_change=True)
    def test_93_points_cannot_waive_detail_floor(self):
        points={'silhouette':29,'forms':24,'materials':18,'lighting':14,'detail':8};perfect={'silhouette':30,'forms':25,'materials':20,'lighting':15,'detail':10}
        with self.assertRaises(AssertionError):self.fixture_gate([points,perfect,perfect])
    def test_incomplete_export_preserves_existing_playback(self):
        source=self.folder/'source';source.mkdir();(source/'main_island.blend').write_bytes(b'source fixture');dest=self.folder/'bank';dest.mkdir();manifest=dest/'manifest.json';manifest.write_text('existing playable manifest');raw=self.folder/'raw';raw.mkdir()
        cfg={'candidate_id':'island-test','motion':{'orbit':1.}}
        with patch.object(assets,'SOURCE',source),patch.object(assets,'BANK',dest),patch.object(assets,'config',return_value=cfg),patch.object(assets,'source_check',return_value='freeze'),patch.object(assets,'proof_names',return_value=['view']):
            with self.assertRaises(FileNotFoundError):assets.export(raw)
        self.assertEqual(manifest.read_text(),'existing playable manifest')

    def test_retained_window_or_video_cannot_be_replaced_after_capture(self):
        window=self.folder/'window.png';video=self.folder/'gallery_motion.mp4'
        window.write_bytes(b'captured window');video.write_bytes(b'captured movie')
        capture={'ordinary_window':{'capture':window.name,'capture_sha256':assets.sha(window)},'motion_video':{'file':video.name,'sha256':assets.sha(video),'frames':12}}
        review.validate_media_bindings(capture,{'orbit':12},self.folder)
        for path in [window,video]:
            with self.subTest(path=path.name):
                original=path.read_bytes();path.write_bytes(b'stale replacement')
                with self.assertRaises(AssertionError):review.validate_media_bindings(capture,{'orbit':12},self.folder)
                path.write_bytes(original)

    def test_temporal_evidence_uses_actual_manifest_playback_order(self):
        from tools.analyze_fire_veinhold_material_motion import analyze
        bank=self.folder/'bank';bank.mkdir();names=[]
        for i in range(13):
            name=f'orbit/{i:04}.png';path=bank/name;path.parent.mkdir(exist_ok=True)
            Image.new('RGB',(480,320),(i*17,20,40)).save(path);names.append(name)
        names.reverse();(bank/'manifest.json').write_text(json.dumps({'candidate_id':'fixture','source_freeze_sha256':'fixture','cases':[{'id':'orbit_motion','duration':.2,'frames':names}]}))
        output=self.folder/'motion';analyze(output,bank=bank,segments=['orbit'],loop_segments=[])
        measured=json.loads((output/'temporal_metrics.json').read_text())
        self.assertEqual(measured['sequences']['orbit']['ordered_source_frames'],names[:12])

    def test_corrupt_inclusive_loop_endpoint_is_rejected(self):
        from tools.analyze_fire_veinhold_material_motion import analyze
        bank=self.folder/'bank';bank.mkdir();names=[]
        for i in range(13):
            name=f'orbit/{i:04}.png';path=bank/name;path.parent.mkdir(exist_ok=True)
            value=round(80+30*math.sin(i*2*math.pi/12))
            Image.new('RGB',(480,320),(value,30,40)).save(path);names.append(name)
        manifest={'candidate_id':'fixture','source_freeze_sha256':'fixture','cases':[{'id':'orbit_motion','duration':.2,'frames':names}]}
        (bank/'manifest.json').write_text(json.dumps(manifest));output=self.folder/'motion'
        with contextlib.redirect_stdout(io.StringIO()):analyze(output,bank=bank,segments=['orbit'],loop_segments=['orbit'])
        measured=json.loads((output/'temporal_metrics.json').read_text())
        review.validate_temporal_bindings(measured,manifest,bank,['orbit'])
        measured['sequences']['orbit']['ordered_source_frames'].reverse()
        with self.assertRaisesRegex(AssertionError,'different playback order'):review.validate_temporal_bindings(measured,manifest,bank,['orbit'])
        Image.new('RGB',(480,320),'white').save(bank/names[-1])
        with self.assertRaisesRegex(AssertionError,'endpoint does not close'):analyze(output,bank=bank,segments=['orbit'],loop_segments=['orbit'])

    def test_gallery_source_substitution_or_missing_reduced_captures_is_rejected(self):
        bank=self.folder/'bank';bank.mkdir();name='orbit/0000.png';path=bank/name;path.parent.mkdir();Image.new('RGB',(480,320),'#203040').save(path)
        with Image.open(path) as source:picture=source.convert('RGB').resize((960,640),Image.Resampling.NEAREST)
        image=self.folder/'game.png';picture.save(image)
        case={'id':'orbit_motion','duration':.2,'frames':[name]*13,'reduced_frame':name};manifest={'cases':[case]}
        expected=[f'reduced_motion/orbit_motion_{i:04}.png' for i in [0,6,11]]
        for item in expected:
            target=self.folder/item;target.parent.mkdir(exist_ok=True);picture.save(target)
        normal={'source_frame':name,'production_picture_sha256':hashlib.sha256(picture.tobytes()).hexdigest(),'game_capture':image.name,'game_capture_sha256':assets.sha(image)}
        reduced={'source_frame':name,'production_picture_sha256':normal['production_picture_sha256'],'samples':12,'unique_source_frames':1,'unique_production_pictures':1,'captures':expected,'capture_sha256':{item:assets.sha(self.folder/item) for item in expected}}
        capture={'ui_text_scale':1.,'normal':{case['id']:normal},'reduced_motion':{case['id']:reduced}}
        review.validate_gallery_bindings(capture,manifest,self.folder,bank)
        for field,value in [('source_frame','different.png'),('production_picture_sha256','unrelated')]:
            with self.subTest(field=field):
                original=normal[field];normal[field]=value
                with self.assertRaises(AssertionError):review.validate_gallery_bindings(capture,manifest,self.folder,bank)
                normal[field]=original
        for field,value in [('source_frame','different.png'),('production_picture_sha256','unrelated')]:
            with self.subTest(reduced_field=field):
                original=reduced[field];reduced[field]=value
                with self.assertRaises(AssertionError):review.validate_gallery_bindings(capture,manifest,self.folder,bank)
                reduced[field]=original
        Image.new('RGB',(960,640),'red').save(image);normal['game_capture_sha256']=assets.sha(image)
        with self.assertRaisesRegex(AssertionError,'Native Gallery picture differs'):review.validate_gallery_bindings(capture,manifest,self.folder,bank)
        picture.save(image);normal['game_capture_sha256']=assets.sha(image)
        for name,record in [(image.name,normal),*((name,reduced) for name in expected)]:
            with self.subTest(border_file=name):
                target=self.folder/name
                with Image.open(target) as original:changed=original.convert('RGB')
                changed.putpixel((0,0),(255,0,0));changed.save(target)
                key='game_capture_sha256' if record is normal else 'capture_sha256'
                if record is normal:record[key]=assets.sha(target)
                else:record[key][name]=assets.sha(target)
                with self.assertRaisesRegex(AssertionError,'Native Gallery picture differs'):review.validate_gallery_bindings(capture,manifest,self.folder,bank)
                picture.save(target)
                if record is normal:record[key]=assets.sha(target)
                else:record[key][name]=assets.sha(target)
        reduced['captures']=[];reduced['capture_sha256']={}
        with self.assertRaisesRegex(AssertionError,'Missing Reduced Motion'):review.validate_gallery_bindings(capture,manifest,self.folder,bank)

    def test_window_dimensions_and_retained_artwork_are_bound_to_source(self):
        bank=self.folder/'bank';bank.mkdir();source=bank/'first.png';Image.new('RGB',(480,320),'#203040').save(source)
        layout=review.ordinary_window_layout();window=self.folder/'window.png';image=Image.new('RGB',(960,640),'black')
        x,y,w,h=layout['window_picture_rect']
        with Image.open(source) as picture:image.paste(picture,(x,y))
        image.save(window);record={**layout,'source_frame':source.name,'source_file_sha256':assets.sha(source),'exact_source_rgb_preserved':True,'capture':window.name,'capture_sha256':assets.sha(window)}
        capture={'ordinary_window':record};manifest={'cases':[{'frames':[source.name]}]}
        review.validate_window_picture(capture,manifest,self.folder,bank)
        for size in [(12,12),(960,640)]:
            with self.subTest(size=size):
                Image.new('RGB',size,'red').save(window);record['capture_sha256']=assets.sha(window)
                with self.assertRaises(AssertionError):review.validate_window_picture(capture,manifest,self.folder,bank)
        image.save(window);record['capture_sha256']=assets.sha(window);record['window_picture_rect'][0]+=1
        with self.assertRaisesRegex(AssertionError,'layout mismatch'):review.validate_window_picture(capture,manifest,self.folder,bank)

class MainIslandExportTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.addCleanup(self.tmp.cleanup);self.root=Path(self.tmp.name)
        self.source=self.root/'source';self.raw=self.root/'raw';self.bank=self.root/'bank'
        for p in [self.source,self.raw,self.bank,self.root/'assets/ui/gallery']:p.mkdir(parents=True)
        (self.source/'main_island.blend').write_bytes(b'fixture source')
        palette=self.root/'palette.json';palette.write_text(json.dumps([v for i in range(128) for v in [i,i,i]]))
        self.cfg={'candidate_id':'export-test','palette':'palette.json','motion':{name:1/60 for name in ['a','b','c','d']},'budgets':{'source_and_playback_bytes':10000000}}
        common={'candidate_id':'export-test','source_freeze_sha256':'freeze','blend_sha256':assets.sha(self.source/'main_island.blend')}
        views=['view_01_wnw_neutral.png'];sections=['section_a.png','section_b.png'];motion=[f'{name}/{i:04}.png' for name in self.cfg['motion'] for i in range(2)]
        for name in views+sections+motion:
            path=self.raw/name;path.parent.mkdir(exist_ok=True);Image.new('RGB',(480,320),(25,30,40)).save(path)
        for filename,names in [('raw_proof_report.json',views),('technical_sections_report.json',sections),('raw_render_all_report.json',motion)]:
            (self.raw/filename).write_text(json.dumps({**common,'rendered_files':{n:assets.sha(self.raw/n) for n in names}}))
        (self.source/'palette_calibration.json').write_text(json.dumps({**common,'pass':True,'palette_sha256':assets.sha(palette)}))
        (self.bank/'manifest.json').write_text('previous manifest');(self.bank/'section_a.png').write_bytes(b'previous picture')
        stack=contextlib.ExitStack();self.addCleanup(stack.close)
        for key,value in [('ROOT',self.root),('SOURCE',self.source),('BANK',self.bank)]:stack.enter_context(patch.object(assets,key,value))
        stack.enter_context(patch.object(assets,'config',return_value=self.cfg));stack.enter_context(patch.object(assets,'source_check',return_value='freeze'));stack.enter_context(patch.object(assets,'proof_names',return_value=['view_01_wnw_neutral']))
    def snapshot(self):return {str(p.relative_to(self.bank)):p.read_bytes() for p in self.bank.rglob('*') if p.is_file()}
    def test_late_encoding_failure_preserves_every_old_bank_byte(self):
        from tools import export_fire_veinhold_material_study as exporter
        original=exporter.ExactPaletteQuantizer;before=self.snapshot()
        class Interrupted:
            def __init__(self,palette):self.real=original(palette);self.calls=0
            def quantize(self,image):
                self.calls+=1
                if self.calls==2:raise OSError('injected encoding failure')
                return self.real.quantize(image)
        with patch.object(exporter,'ExactPaletteQuantizer',Interrupted):
            with self.assertRaisesRegex(OSError,'encoding failure'):assets.export(self.raw)
        self.assertEqual(self.snapshot(),before)
    def test_staged_validation_failure_preserves_old_bank(self):
        before=self.snapshot()
        with patch.object(assets,'check_bank',side_effect=AssertionError('invalid staged bank')):
            with self.assertRaisesRegex(AssertionError,'invalid staged bank'):assets.export(self.raw)
        self.assertEqual(self.snapshot(),before)
    def test_failed_promotion_rolls_back_old_directory(self):
        before=self.snapshot();rename=Path.rename
        def fail_stage(path,target):
            if path.name=='candidate':raise OSError('injected promotion failure')
            return rename(path,target)
        with patch.object(Path,'rename',fail_stage):
            with self.assertRaisesRegex(OSError,'promotion failure'):assets.export(self.raw)
        self.assertEqual(self.snapshot(),before)
    def test_complete_bank_replaces_old_files_and_rejects_reordered_motion(self):
        with contextlib.redirect_stdout(io.StringIO()):assets.export(self.raw)
        self.assertTrue(assets.check_bank(emit=False)['pass'])
        path=self.bank/'manifest.json';manifest=json.loads(path.read_text());case=next(c for c in manifest['cases'] if c['id']=='a_motion');case['frames'].reverse();path.write_text(json.dumps(manifest))
        with self.assertRaisesRegex(AssertionError,'Runtime motion order'):assets.check_bank(emit=False)
    def test_still_resume_rejects_overwritten_rgb_or_semantic_mask(self):
        from tools import prepare_fire_veinhold_main_island as preparation
        masks=self.root/'masks';masks.mkdir();mask=masks/'view.png';Image.new('RGB',(480,320),(0,255,255)).save(mask)
        name='view_01_wnw_neutral';self.cfg['palette_training_views']=[name]
        rgb=self.raw/(name+'.png');manifest=masks/'capture.json'
        manifest.write_text(json.dumps({'views':{name:{'file':mask.name,'sha256':assets.sha(mask),'source_rgb_sha256':assets.sha(rgb)}}}))
        path=self.source/'palette_calibration.json';calibration=json.loads(path.read_text());calibration.update(raw_proof_report_sha256=assets.sha(self.raw/'raw_proof_report.json'),semantic_mask_manifest='masks/capture.json',semantic_mask_manifest_sha256=assets.sha(manifest));path.write_text(json.dumps(calibration))
        with patch.object(preparation,'ROOT',self.root):
            preparation.validate_stills(self.raw)
            for path in [rgb,mask]:
                with self.subTest(path=path.name):
                    before=path.read_bytes();path.write_bytes(b'overwritten cache')
                    with self.assertRaises(AssertionError):preparation.validate_stills(self.raw)
                    path.write_bytes(before)

if __name__=='__main__':unittest.main()
