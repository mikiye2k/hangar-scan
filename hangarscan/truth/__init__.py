"""TRUTH SIDE. The only package that opens STL files.

It builds the simulated world, simulates sensor measurements and audits the run
(collisions, coverage). The pipeline package never imports this package; only
hangarscan.executor moves data across the boundary, and only sensor-frame
measurements cross it.
"""
