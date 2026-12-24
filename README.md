# Essential Shader Nodes

This repository contains a Python script using the Blender API to create node groups that are useful for working with game assets.

<img width="858" height="578" alt="image" src="https://github.com/user-attachments/assets/cc5d1038-4ea1-4545-a704-0052c01a497a" />

- **Create Normal Z**  
  Creates the Z-component (blue-channel) of a normal map based on the X and Y components.

- **Create Signed Normal Z**  
  Creates the Z-component (blue-channel) of a *signed* normal map based on the X and Y components.

- **Normal Map Signed**  
  Similar in function to the built-in 'Normal Map' node allowing negative strength values. Avoids converting from signed -> unsigned -> signed.

- **Color to Signed Normal**  
  Converts a normal map from color to a signed vector in the range of (-1 to +1).

- **Signed Normal to Color**  
  Converts a signed vector normal map to the color range of (0 to 1).

- **Combine Normal**  
  Combines a signed normal texture with an additional normal map. Exposes positive or negative strength values and an influence value which accepts a texture mask input.

- **UV Mapping**  
  Compacts a UV texture-coordinate node setup allowing scale, translation, and rotation.
  
- **ID Mask**  
  Create an ID mask by comparing a color input to a target color. Matched colors within a small tolerance create a white output which can be used as a mask.
