"""PIPELINE SIDE. Never opens the object STL and never reads simulator truth.

Inputs it is allowed to use: the hangar STL (the published map), config files
(hardware specs, installed layout, surveyed target coordinates), and the
measurements that real instruments report (points and target centres in the
sensor frame). Every pose it uses is its own estimate.
"""
