"""Picture and sound of the vertical film of M001 in one go. usage: python make_reels.py <out.mp4> [--full]
720x1280 by default; --full keeps 1080x1920. The parts stay beside the result as .silent.mp4 and .wav, and are used again if they are there."""
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    dst, full = (sys.argv[1], '--full' in sys.argv)
    stem = os.path.join(os.path.dirname(os.path.abspath(dst)), 'reels')
    silent, sound = (stem + '.silent.mp4', stem + '.wav')
    if not os.path.exists(silent):
        subprocess.check_call([sys.executable, os.path.join(HERE, 'build_reels.py'), silent])
    if not os.path.exists(sound):
        subprocess.check_call([sys.executable, os.path.join(HERE, 'build_reels_sound.py'), sound])
    size = [] if full else ['-vf', 'scale=720:1280:flags=lanczos']
    subprocess.check_call(['ffmpeg', '-y', '-loglevel', 'error', '-i', silent, '-i', sound, *size, '-c:v', 'libx264', '-preset', 'slow', '-crf', '18' if full else '19', '-pix_fmt', 'yuv420p', '-r', '30',
                           '-c:a', 'aac', '-b:a', '192k', '-map_metadata', '-1', '-movflags', '+faststart', '-shortest', dst])


if __name__ == '__main__':
    main()
