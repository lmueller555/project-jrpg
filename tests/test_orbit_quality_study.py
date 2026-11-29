"""Image-bound study provenance, camera preservation and production isolation."""
from hashlib import sha256
import json
from pathlib import Path
import subprocess
import sys
import unittest
from types import SimpleNamespace
from unittest.mock import patch
from tools import build_prologue_orbit as orbit_builder
from PIL import Image
from tools.prologue_orbit_quality import ROOT,STUDY_SOURCE,STUDY_REVIEW,frame_indices,study_paths,reference_weights,land_height


def digest(path):return sha256(path.read_bytes()).hexdigest()


class OrbitQualityStudyTests(unittest.TestCase):
    def test_protected_production_sources_and_picture_banks_are_unchanged(self):
        protected=json.loads((STUDY_SOURCE/'protected_references.json').read_text())
        self.assertGreater(len(protected),1000)
        for name,expected in protected.items():
            with self.subTest(path=name):self.assertEqual(digest(ROOT/name),expected)

    def test_new_material_masters_are_native_double_dimensions_and_hash_bound(self):
        data=json.loads((STUDY_SOURCE/'generation.json').read_text())
        self.assertEqual(len(data['generations']),4)
        for row in data['generations']:
            for key,hkey in [('master','sha256'),('prompt','prompt_sha256'),('reference','reference_sha256')]:
                self.assertEqual(digest(ROOT/row[key]),row[hkey])
            with Image.open(ROOT/row['master']) as im:self.assertEqual(im.size,(1254,1254))
            with Image.open(ROOT/row['reference']) as im:self.assertEqual(im.size,(627,627))

    def test_paint_reference_weights_select_the_matching_view_without_a_brightness_dip(self):
        self.assertEqual(reference_weights(0),{'000':1,'090':0,'180':0})
        self.assertEqual(reference_weights(90),{'000':0,'090':1,'180':0})
        self.assertEqual(reference_weights(180),{'000':0,'090':0,'180':1})
        self.assertEqual(reference_weights(45),{'000':.5,'090':.5,'180':0})
        self.assertEqual(reference_weights(135),{'000':0,'090':.5,'180':.5})
        receipt=json.loads((STUDY_REVIEW/'review_receipt.json').read_text())
        for label,record in receipt['renderer_records'].items():
            if not label.startswith('candidate/'):continue
            for row in record['cameras']:
                self.assertGreater(row['study_paint_weight_nodes'],0)
                for key,expected in reference_weights(row['camera']['orbit_degrees']).items():self.assertAlmostEqual(row['study_paint_weights'][key],expected,places=6)

    def test_volcano_platform_cut_has_no_height_jump_at_the_old_boundary(self):
        # The old y<45 clamp dropped tens of metres across this 2mm step.
        samples=[land_height(0,y,abs(y-65)/125,127,True,True,29) for y in (44.999,45.001)]
        self.assertLess(abs(samples[1]-samples[0]),.1)
        floor=land_height(0,65,0,127,True,True,29)
        rims=[land_height(0,y,abs(y-65)/125,127,True,True,29) for y in (37,93)]
        self.assertGreater(min(rims),floor+10)

    def test_surface_paintings_are_bound_to_actual_candidate_guides(self):
        data=json.loads((STUDY_SOURCE/'paint/generation.json').read_text())
        self.assertEqual(len(data['generations']),3)
        for row in data['generations']:
            self.assertEqual(digest(ROOT/row['master']),row['master_sha256'])
            self.assertEqual(digest(ROOT/row['prompt']),row['prompt_sha256'])
            for name,expected in row['references'].items():self.assertEqual(digest(ROOT/name),expected)
            with Image.open(ROOT/row['master']) as im:self.assertEqual(im.size,(1536,1024))

    def test_original_asset_native_control_reconstructs_live_side_view(self):
        with Image.open(STUDY_REVIEW/'control/1x/frame_0150.png') as actual:
            with Image.open(ROOT/'assets/story/fire_veinhold_opening/continuation/orbit/frame_0150.png') as expected:
                self.assertEqual(actual.convert('RGB').tobytes(),expected.convert('RGB').tobytes())

    def test_study_paths_and_invalid_arguments_cannot_select_production_outputs(self):
        for variant in ('candidate','control','guides'):
            for scale in (1.,2.):
                source,review=study_paths(variant,scale)
                self.assertTrue(source.is_relative_to(STUDY_SOURCE));self.assertTrue(review.is_relative_to(STUDY_REVIEW))
        self.assertEqual(frame_indices('300,0,0,150'),[0,150,300])
        for value in ('','-1','301'):
            with self.assertRaises(ValueError):frame_indices(value)
        for scale in (.5,0,3):
            with self.assertRaises(ValueError):study_paths('candidate',scale)
        with self.assertRaises(ValueError):study_paths('../../continuation',2)
        # Errors happen before Blender or any write-capable preparation runs.
        for flags in [('--study-frames','301'),('--scale','3'),('--render',),('--check',)]:
            result=subprocess.run([sys.executable,str(ROOT/'tools/build_prologue_orbit.py'),'--quality-study','candidate',*flags],cwd=ROOT,capture_output=True,text=True)
            self.assertNotEqual(result.returncode,0);self.assertNotIn('Blender',result.stdout)

    def test_study_launch_never_runs_production_prepare_or_post_export(self):
        args=SimpleNamespace(quality_study='candidate',scale=2.,study_frames='150',
            check=False,write_recipe=False,preview=False,render=False,
            patch_continuation=False,patch_frozen_cast=False,base_only=False,
            blender='/unused/blender')
        with patch.object(orbit_builder,'parse_args',return_value=args), patch.dict(sys.modules,{'bpy':None}), \
             patch.object(orbit_builder,'prepare_projection_plate',side_effect=AssertionError('Production preparation')), \
             patch.object(orbit_builder,'finish_exports',side_effect=AssertionError('Production post-export')), \
             patch.object(orbit_builder.subprocess,'call',return_value=0) as launch:
            self.assertEqual(orbit_builder.main(),0)
            command=launch.call_args.args[0]
            self.assertIn('--python-exit-code',command)
            self.assertEqual(command[command.index('--python-exit-code')+1],'1')

    def test_actual_rendered_camera_samples_preserve_the_live_path(self):
        live=json.loads((ROOT/'assets/story/fire_veinhold_opening/continuation/orbit/cameras.json').read_text())
        receipt=json.loads((STUDY_REVIEW/'review_receipt.json').read_text())
        for label,record in receipt['renderer_records'].items():
            settings=record['settings'];self.assertEqual(settings['samples'],16)
            for row in record['cameras']:
                expected=live[row['index']]
                self.assertAlmostEqual(row['time_seconds'],expected['time_seconds'])
                for key in ('position','target','up'):
                    for a,b in zip(row['camera'][key],expected['camera'][key]):self.assertAlmostEqual(a,b)
                for key in ('orbit_degrees','fov_degrees'):self.assertAlmostEqual(row['camera'][key],expected['camera'][key])
                self.assertEqual(row['landmarks'],expected['landmarks'])
            self.assertEqual(settings['frames'],[r['index'] for r in record['cameras']])

    def test_renderer_and_packager_inputs_are_bound_to_actual_artifacts(self):
        receipt=json.loads((STUDY_REVIEW/'review_receipt.json').read_text())
        for record in receipt['renderer_records'].values():
            for name,expected in record['settings']['source_inputs'].items():
                with self.subTest(path=name):self.assertEqual(digest(ROOT/name),expected)
        self.assertEqual(receipt['preview_builder_sha256'],digest(ROOT/'tools/build_orbit_quality_previews.py'))
        self.assertEqual(digest(ROOT/receipt['packed_scene']['file']),receipt['packed_scene']['sha256'])
        for name,expected in receipt['artifact_sha256'].items():
            with self.subTest(path=name):self.assertEqual(digest(ROOT/name),expected)

    def test_selected_2x_renders_and_downsamples_use_the_same_framing(self):
        for i in (0,43,98,150,202,300):
            with Image.open(STUDY_REVIEW/f'candidate/2x/frame_{i:04d}.png') as im:
                self.assertEqual(im.size,(1920,1280));expected=im.convert('RGB').resize((960,640),Image.Resampling.LANCZOS)
            with Image.open(STUDY_REVIEW/f'candidate_display/frame_{i:04d}.png') as im:self.assertEqual(im.tobytes(),expected.tobytes())
        with Image.open(STUDY_REVIEW/'candidate/1x/frame_0150.png') as im:self.assertEqual(im.size,(960,640))
        with Image.open(STUDY_REVIEW/'control/2x/frame_0150.png') as im:self.assertEqual(im.size,(1920,1280))

    def test_motion_uses_actual_60fps_frames_and_excludes_inclusive_terminal(self):
        receipt=json.loads((STUDY_REVIEW/'review_receipt.json').read_text())
        for clip in receipt['motion']:
            stream=json.loads(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height,r_frame_rate,nb_frames','-of','json',str(STUDY_REVIEW/clip['file'])]))['streams'][0]
            self.assertEqual(stream['r_frame_rate'],'60/1');self.assertEqual([stream['width'],stream['height']],[960,640])
            self.assertEqual(int(stream['nb_frames']),clip['displayed_frames'])
            self.assertEqual(clip['inclusive_samples'],clip['displayed_frames']+1)
            self.assertEqual(clip['terminal_index']-clip['first_index'],clip['displayed_frames'])
            rendered=receipt['renderer_records']['candidate/1x']['frame_sha256']
            self.assertTrue(all(f'frame_{i:04d}.png' in rendered for i in range(clip['first_index'],clip['terminal_index']+1)))
        with Image.open(STUDY_REVIEW/'motion_preview.gif') as gif:
            self.assertEqual(receipt['gif']['source_samples'],30)
            self.assertEqual(gif.n_frames,receipt['gif']['encoded_frames']);self.assertLessEqual(gif.n_frames,30);duration=0
            for i in range(gif.n_frames):gif.seek(i);duration+=gif.info['duration']
            self.assertEqual(duration,1500)


if __name__=='__main__':unittest.main()
