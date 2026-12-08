# External tools and source attribution

The top-level MIT license applies to original VISMORE code. It does not replace the licenses of externally installed packages, tools, model weights, reference atlases or datasets.

The supplemental Python wrappers are identified individually in the source manifest. Some call MATLAB focal stacking, CIDRE and MIST. The local focal-stack assets include a third-party copyright attribution, and the inspected CIDRE directory did not establish a complete redistribution license. Their implementations were therefore not copied wholesale into this repository. Install the original tools and retain their authors' notices and applicable licenses. The wrapper READMEs describe the expected local paths.

Cellpose model weights and the Cellpose package are external dependencies. Keep the intended cyto3 model and record the model version/hash for reproducibility. Imaris conversion, MATLAB, Fiji/ImageJ and reference brain atlases are also external to this MIT code release.

Before adding any third-party implementation to the repository, record its upstream location and version and include its original license and attribution. The current package does not claim that external code or data have been relicensed under MIT.
