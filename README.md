# Essential Shader Nodes

This repository contains a Python script using the Blender API to create node groups that are useful for working with game assets. Alternatively you can download a minimal `.blend` file from [**Releases**](https://github.com/ja-to/Essential-Shader-Nodes/releases) to use as an Asset Library.

<img width="858" height="578" alt="image" src="https://github.com/user-attachments/assets/cc5d1038-4ea1-4545-a704-0052c01a497a" />

# Who are these nodes for?

These nodes resolve some pain-points I've experienced when working with finished game assets (*modding*) or creating my own. See the video below where the `Combine Normal` and `Normal Map Signed` node allow you to easily layer numerous normal maps in a simple and accurate way — begone Overlay blending!

https://github.com/user-attachments/assets/be16b0f0-9636-4d7c-9717-6cc2254249fe

# Included Node Groups

- **ID Mask**  
  Create an ID mask by comparing a color input to a target color. Matched colors within a small tolerance create a white output which can be used as a mask

- **UV Mapping**  
  Compacts a UV texture-coordinate node setup allowing scale, translation, and rotation.

- **Create Normal Z**  
  Creates the Z-component (blue-channel) of a normal map based on the X and Y components.

- **Create Signed Normal Z**  
  Creates the Z-component (blue-channel) of a *signed* normal map based on the X and Y components.

- **Normal Map Signed**  
  Generates a tangent-space normal map from an unsigned normal.

- **Color to Signed Normal**  
  Converts a normal map from color to a signed vector in the range of (-1 to +1)

- **Signed Normal to Color**  
  Converts a signed vector normal map to the color range of (0 to 1)

- **Combine Normal**  
  Combines a signed normal with an additional normal map. Exposes positive or negative strength values and an influence value which accepts an image mask input.
