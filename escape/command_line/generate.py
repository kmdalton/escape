"""
A simple tool to generate 3D energy landscapes that look plausible for figures, presentations, and lectures. Not intended to fool any actual physical chemists. 
"""

def main():
    from matplotlib import pyplot as plt
    from escape.landscape import GMLandscape


    from argparse import ArgumentParser
    parser = ArgumentParser(__doc__)
    parser.add_argument("-i", "--input", type=str, default=None, help="Optionally just plot a saved file and quit rather than generating new landscapes.")
    parser.add_argument("-n", "--num-peaks", type=int, default=10)
    parser.add_argument("-w", "--relative-width", type=float, default=2.0, 
        help='Controls how much of the funnel is visible in units of standard deviations away from the closest energy well')
    parser.add_argument("-g", "--grid-points", type=int, default=100,
        help='The fineness of the grid over which the landscape is plotted.')
    parser.add_argument("-m", "--scale-min", type=float, default=0.3,
        help='A number between zero and one that sets the minimum width of energy wells')
    parser.add_argument("-t", "--type", choices=['mesh', 'contour'], help='Type of plot to draw')
    parser = parser.parse_args()
    if parser.input is not None:
        l = GMLandscape.from_file(parser.input)
        ax = l.plot_contour()
        plt.show()
    else:
        l = GMLandscape.get_random(
            parser.num_peaks,
            parser.relative_width,
            parser.grid_points,
            parser.scale_min,
        )

        ax = l.plot_contour()
        plt.show()

        default_filename = 'landscape.json'
        while True:
            response = input("Save to file? [Y/n]")
            if response == '' or response.lower()[0] == 'y':
                response = input(f"Filename ['{default_filename}']")
                if response == '':
                    response = default_filename
                l.save(response)
                break
            elif response.lower()[0] == 'n':
                break
