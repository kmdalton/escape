"""
Make an animated rotation series of a landscape.
"""
from escape.landscape import GMLandscape
from argparse import ArgumentParser
from matplotlib import pyplot as plt
import matplotlib.animation as animation

def main():
    parser = ArgumentParser(__doc__)
    parser.add_argument("jsonfile", type=str)
    parser.add_argument("-e", "--elevation", type=float, default=15., help="Elevation angle in degrees")
    parser.add_argument("-f", "--fps", type=int, default = 100, help="Frames per second to render")
    parser.add_argument("-o", "--output", type=str, default = None, help="Save rendering to file (ie. 'spin.gif' or 'spin.mp4').")
    parser.add_argument("-s", "--stride", type=int, default = 1, help="Spacing in degrees between frames.")
    parser = parser.parse_args()


    l = GMLandscape.from_file(parser.jsonfile)

    f = plt.figure()
    ax = f.add_subplot(projection='3d')
    l.plot_contour(ax)

    def rotate(index):
        # Cycle through a full rotation of elevation, then azimuth, roll, and all
        azim = index * parser.stride
        roll = 0.
        elev = parser.elevation
        # Update the axis view and title
        ax.view_init(elev, azim, roll)
        #plt.title('Elevation: %d°, Azimuth: %d°, Roll: %d°' % (elev, azim, roll))
    rotate(0)

    frames = 360 // parser.stride
    interval = 1000. / parser.fps
    ani = animation.FuncAnimation(f, rotate, frames, interval=interval)
    plt.show()
    if parser.output is not None:
        ani.save(parser.output, fps=parser.fps)
