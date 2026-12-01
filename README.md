# Essential Shader Nodes

This repository contains a Python script using the Blender API to create node groups that are useful for working with game assets.

<img width="692" height="467" alt="image" src="https://github.com/user-attachments/assets/a22dfe96-f77c-424d-9352-c9a77b50241e" />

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
