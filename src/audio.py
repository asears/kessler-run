from pydub import AudioSegment
from pydub.generators import Sine, Square, Triangle, Sawtooth, WhiteNoise
import pygame
import io

def generate_background_music():
    # 128 bpm = 468.75 ms per beat
    beat_duration = 468.75
    
    # Generate a kick drum sound
    kick = Sine(60).to_audio_segment(duration=100).apply_gain(-10).fade_out(50)
    
    # Generate a snare sound
    snare = WhiteNoise().to_audio_segment(duration=100).apply_gain(-15).fade_out(50)

    # Generate a hi-hat sound
    # hi_hat = WhiteNoise().to_audio_segment(duration=50).high_pass_filter(10000).apply_gain(-20).fade_out(25)

    # Create a simple beat pattern
    beat = AudioSegment.silent(duration=beat_duration * 4)
    for i in range(4):
        beat = beat.overlay(kick, position=i * beat_duration)
        beat = beat.overlay(snare, position=(i + 0.5) * beat_duration)
        # beat = beat.overlay(hi_hat, position=(i + 0.25) * beat_duration)
        # beat = beat.overlay(hi_hat, position=(i + 0.75) * beat_duration)

    beat = beat * 2 # 8 beats

    # Generate a more ambient, spacey tune
    bass = Sawtooth(110).to_audio_segment(duration=beat_duration * 8).fade_in(1000).fade_out(1000) - 10
    harmony = Square(220).to_audio_segment(duration=beat_duration * 8).fade_in(1000).fade_out(1000) - 15
    # melody = Triangle(440).to_audio_segment(duration=beat_duration * 8).fade_in(1000).fade_out(1000) - 20
    
    background_music = bass.overlay(harmony).overlay(beat) #.overlay(melody)
    
    # Add some guitar
    # guitar = Sine(330).to_audio_segment(duration=beat_duration * 2).fade_in(500).fade_out(500) - 12
    # background_music = background_music.overlay(guitar, position=beat_duration * 4)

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

def generate_pan_hit_sound():
    # Simulate a pan hit with a spoon
    spoon_hit = Square(1500).to_audio_segment(duration=50).apply_gain(-10)
   #  pan_reverb = Sine(200).to_audio_segment(duration=300).apply_gain(-20).fade_out(250)
    pan_hit_sound = spoon_hit# .overlay(pan_reverb)

    # Export to a buffer
    buf = io.BytesIO()
    pan_hit_sound.export(buf, format="wav")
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
    sound_buffer = generate_pan_hit_sound()
    sound = pygame.mixer.Sound(sound_buffer)
    sound.play()

def play_blastoff_sound():
    sound_buffer = generate_blastoff_sound()
    sound = pygame.mixer.Sound(sound_buffer)
    sound.play()
