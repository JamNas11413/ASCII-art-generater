import os
import argparse
import sys
from PIL import Image

# Characters ordered from darkest visual weight to lightest
ASCII_CHARS = ["@", "#", "S", "%", "?", "*", "+", ";", ":", ",", "."]  


def resize_image(image, new_width=100): ###
	"""Resizes the image while maintaining aspect ratio and correcting for font height."""
	width, height = image.size
	aspect_ratio = height / width
	new_height = int(new_width * aspect_ratio * 0.55)
	return image.resize((new_width, new_height))


def grayscale_image(image):
	"""Converts the image to grayscale (L mode)."""
	return image.convert("L")


def pixels_to_ascii(image):
	"""Maps grayscale pixel values (0-255) to the ASCII character list."""
	pixels = image.getdata()
	characters = "".join([ASCII_CHARS[pixel // 25] for pixel in pixels])
	return characters


def generate_ascii_art(image_input, new_width=100):
	"""Main workflow to convert an image file path or PIL Image into an ASCII art string.

	Args:
		image_input: Path to an image file (str) or a PIL Image instance.
	Returns:
		ASCII art string on success, or an error string starting with 'Error:' on failure.
	"""
	try:
		if isinstance(image_input, Image.Image):
			image = image_input
		else:
			image = Image.open(image_input)
	except Exception as e:
		return f"Error: Unable to open image file. {e}"

	image = resize_image(image, new_width)
	image = grayscale_image(image)

	ascii_str = pixels_to_ascii(image)
	img_width = image.width
	ascii_art = "\n".join([ascii_str[i:i + img_width] for i in range(0, len(ascii_str), img_width)])
	return ascii_art


def save_art(art, out_path):
	try:
		with open(out_path, "w", encoding="utf-8") as f:
			f.write(art)
		return True, None
	except Exception as e:
		return False, str(e)


def process_file(path, width, save, out):
	art = generate_ascii_art(path, new_width=width)
	if isinstance(art, str) and art.startswith("Error:"):
		return False, art

	if save:
		# Determine output path
		if out:
			out_path = out
			# If out is a directory, create a file name inside it
			if os.path.isdir(out_path):
				base = os.path.splitext(os.path.basename(path))[0]
				out_path = os.path.join(out_path, f"{base}.txt")
		else:
			out_path = os.path.splitext(path)[0] + ".txt"

		ok, err = save_art(art, out_path)
		if not ok:
			return False, f"Error saving file: {err}"
		return True, out_path

	# If not saving, return art text
	return True, art


def process_directory(dir_path, width, out_dir, recursive, save):
	supported = {".png", ".jpg", ".jpeg", ".bmp", ".gif", ".webp"}
	results = []
	for root, dirs, files in os.walk(dir_path):
		for f in files:
			if os.path.splitext(f)[1].lower() in supported:
				full = os.path.join(root, f)
				if save:
					target_dir = out_dir or root
					os.makedirs(target_dir, exist_ok=True)
					ok, detail = process_file(full, width, True, target_dir)
					results.append((full, ok, detail))
				else:
					ok, detail = process_file(full, width, False, None)
					results.append((full, ok, detail))
		if not recursive:
			break
	return results


def build_parser():
	p = argparse.ArgumentParser(description="Convert images to ASCII art.")
	p.add_argument("-i", "--input", required=False, default=None, help="Input file or directory. If omitted you'll be prompted.")
	p.add_argument("-w", "--width", type=int, default=100, help="Width of output ASCII art (characters)")
	p.add_argument("-o", "--output", help="Output file or directory (when saving). If omitted and --save used, saves next to input files.")
	p.add_argument("-s", "--save", dest="save", action="store_true", help="Save ASCII art to .txt files instead of printing (default)")
	p.add_argument("--no-save", dest="save", action="store_false", help="Do not save; print ASCII art to stdout")
	p.set_defaults(save=True)
	p.add_argument("-r", "--recursive", action="store_true", help="Recursively process directories")
	return p


def main(argv=None):
	parser = build_parser()
	args = parser.parse_args(argv)

	inp = args.input
	# If no input provided, prompt the user interactively
	if not inp:
		try:
			inp = input("Enter path to image file or directory: ").strip()
		except (EOFError, KeyboardInterrupt):
			print("No input provided. Exiting.")
			sys.exit(1)

	if os.path.isdir(inp):
		results = process_directory(inp, args.width, args.output, args.recursive, args.save)
		for path, ok, detail in results:
			if ok and args.save:
				print(f"Saved: {detail}")
			elif ok:
				print(f"--- {path} ---\n{detail}\n")
			else:
				print(f"Failed: {path} -> {detail}")
	elif os.path.isfile(inp):
		ok, detail = process_file(inp, args.width, args.save, args.output)
		if ok:
			if args.save:
				print(f"Saved: {detail}")
			else:
				print(detail)
		else:
			print(detail)
	else:
		print(f"Input path not found: {inp}")


if __name__ == "__main__":
	main()

