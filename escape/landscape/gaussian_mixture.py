"""
A simple tool to generate 3D energy landscapes that look plausible for figures, presentations, and lectures. Not intended to fool any actual physical chemists. 
"""

import json
import numpy as np
from matplotlib import pyplot as plt
from scipy.stats import multivariate_normal
import pickle



class GMLandscape():
    def __init__(self, loc, scale, mixture, grid_points, relative_width):
        self.loc = loc
        self.scale = scale
        self.mixture = mixture
        self.grid_points = grid_points
        self.relative_width = relative_width

    @classmethod
    def from_file(cls, file_name):
        with open(file_name, 'r') as f:
            json = f.read()
            kwargs = json.JSONDecoder()(json)
            return cls(**kwargs)

    def to_text(self):
        kwargs = {
            'loc' : self.loc.tolist(),
            'scale' : self.scale.tolist(),
            'mixture' : self.mixture.tolist(),
            'grid_points' : self.grid_points,
            'relative_width' : self.relative_width,
        }
        json = json.JSONEncoder()(kwargs)
        return json

    def save(self, file_name):
        with open(file_name, 'w') as out:
            out.write(self.to_text())

    @classmethod
    def from_file(cls, file_name):
        with open(file_name, 'rb') as f:
            return pickle.load(f)

    @classmethod
    def get_random(cls, num_peaks : int = 10, relative_width : float = 2.0, grid_points : int = 100, scale_min : float = 0.3, **kwargs):
        """
        num_peaks : number of Gaussian peaks to mix into the landscape
        relative_width : controls how much of the funnel you see in units of std deviation from the closet peak
        grid_points : fineness of the 2-d grid to compute. memory usage goes as grid_points**2
        scale_min : the minimum width of peaks
        """
        loc = np.random.random((num_peaks, 2))
        scale = np.random.random((num_peaks, 2))
        scale = np.maximum(scale, scale_min)
        cc = 2.*np.random.random(num_peaks) - 1.
        mixture = np.random.random(num_peaks)
        mixture = mixture / mixture.sum()
        cov = scale.prod(-1) * cc
        S = np.square(scale[...,None]) * np.eye(2)[None,...]
        S[:,0,1] = cov
        S[:,1,0] = cov
        return cls(loc, S, mixture, grid_points, relative_width, **kwargs)

    @property
    def z(self):
        std = np.sqrt(np.diagonal(self.scale, axis1=-2, axis2=-1))
        xmin,ymin = (self.loc - self.relative_width * std).min(0)
        xmax,ymax = (self.loc + self.relative_width * std).max(0)
        x = np.linspace(xmin, xmax, self.grid_points)
        y = np.linspace(ymin, ymax, self.grid_points)
        x,y = np.meshgrid(x, y)
        z = 0.
        for l,s,m in zip(self.loc, self.scale, self.mixture):
            p = multivariate_normal(l, s)
            z -= p.pdf(np.dstack((x,y))) * m
        return z

    @property
    def xyz(self):
        x = np.linspace(0., 1., self.grid_points)
        y = np.linspace(0., 1., self.grid_points)
        x,y = np.meshgrid(x, y)
        return x,y,self.z

    def trim(self, x, y, z):
        border = 1
        edges = np.concatenate((
            z[:border].flatten(),
            z[-border:].flatten(),
            z[:,:border].flatten(),
            z[:,-border:].flatten(),
        ))
        zmax = edges.min()

        idx = z <= zmax
        x,y,z = x[idx],y[idx],z[idx]
        return x,y,z

    def plot_contour(self, ax=None, cmap_name="cividis", contour_levels=50, flatness=2.0, **kwargs):
        if ax is None:
            f = plt.figure()
            ax = f.add_subplot(projection='3d')

        x,y,z = self.xyz
        x,y,z = self.trim(x, y, z)
        z = (z - z.min()) / np.ptp(z)
        ax.tricontour(x, y, z, cmap=cmap_name, levels=contour_levels, **kwargs)
        ax.set_box_aspect((flatness, flatness, 1.))  # aspect ratio is 1:1:1 in data space
        ax.set_axis_off()
        return ax

    def plot_surface(self, ax=None, cmap_name="cividis", antialiased=True, flatness=2.0, **kwargs):
        if ax is None:
            f = plt.figure()
            ax = f.add_subplot(projection='3d')

        x,y,z = self.xyz
        x,y,z = self.trim(x, y, z)
        z = (z - z.min()) / np.ptp(z)
        ax.plot_trisurf(x, y, z, linewidth=0.2, cmap=cmap_name, antialiased=antialiased, **kwargs)
        ax.set_box_aspect((flatness, flatness, 1.))  # aspect ratio is 1:1:1 in data space
        ax.set_axis_off()
        return ax

    def save(self, filename=None):
        with open(filename, 'wb') as out:
            pickle.dump(self, out)

