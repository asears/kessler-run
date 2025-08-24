from pydub import AudioSegment
from pydub.generators import Sine, Square, Triangle, Sawtooth
import pygame
import io

def generate_background_music():
    # 128 bpm = 468.75 ms per beat
    beat_duration = 468.75
    
    # Generate a kick drum sound
    kick = Sine(60).to_audio_segment(duration=100).apply_gain(-10).fade_out(50)
    
    # Create a simple beat pattern
    beat = kick + AudioSegment.silent(duration=beat_duration - 100)
    beat = beat * 8 # 8 beats

    # Generate a more ambient, spacey tune
    bass = Sawtooth(110).to_audio_segment(duration=beat_duration * 8).fade_in(1000).fade_out(1000) - 10
    harmony = Square(220).to_audio_segment(duration=beat_duration * 8).fade_in(1000).fade_out(1000) - 15
    melody = Triangle(440).to_audio_segment(duration=beat_duration * 8).fade_in(1000).fade_out(1000) - 20
    
    background_music = bass.overlay(harmony).overlay(melody).overlay(beat)
    
    # Export to a buffer
    buf = io.BytesIO()
    background_music.export(buf, format="wav")
    buf.seek(0)
    return buf

def generate_collision_sound():
    # Generate a deeper, less harsh collision sound
    noise = Sine(110).to_audio_segment(duration=150).apply_gain(-10).fade_out(100)
    
    # Export to a buffer
    buf = io.BytesIO()
    noise.export(buf, format="wav")
    buf.seek(0)
    return buf

def generate_blastoff_sound():
    # Generate a rising tone for blastoff
    blastoff = Sawtooth(220).to_audio_segment(duration=500).fade_in(200).fade_out(200)
    blastoff = blastoff.set_frame_rate(44100)
    
    # Export to a buffer
    buf = io.BytesIO()
    blastoff.export(buf, format="wav")
    buf.seek(0)
    return buf

def play_background_music():
    music_buffer = generate_background_music()
    pygame.mixer.music.load(music_buffer)
    pygame.mixer.music.play(loops=-1)

def play_collision_sound():
    sound_buffer = generate_collision_sound()
    sound = pygame.mixer.Sound(sound_buffer)
    sound.play()

def play_blastoff_sound():
    sound_buffer = generate_blastoff_sound()
    sound = pygame.mixer.Sound(sound_buffer)
    sound.play()
