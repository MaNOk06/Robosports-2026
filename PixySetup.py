#!/usr/bin/env pybricks-micropython


from pybricks.iodevices import I2CDevice  # Used for Pixy camera via I2C
from pybricks.parameters import Port
from PixySetup import pixy, SIG_ORANGE, SIG_PURPLE, PIXY_X_CENTER, MIN_BLOCK_SIZE
from pybricks.tools import wait
from LineFollowing import ALIGNMENT_THRESHOLD

import ustruct  # For unpacking Pixy I2C data


""" 
SECTION 2: PIXY CAMERA SETUP (I2C)
The Pixy2 camera communicates over I2C.
It is connected to sensor port S2 on the EV3.
We read colour signature data to detect orange (sig 1) and purple (sig 2) balls.
You must have already trained the Pixy camera with:
  Signature 1 = Orange ball
  Signature 2 = Purple ball 
"""

# Pixy2 I2C address (default is 0x54 = 84 decimal)
PIXY_I2C_ADDRESS = 0x54

# Open I2C connection to Pixy on Port S2
pixy = I2CDevice(Port.S2, PIXY_I2C_ADDRESS)

# Pixy2 camera frame dimensions (pixels)
PIXY_X_CENTER = 157   # Horizontal centre of camera frame (0–315)
PIXY_Y_CENTER = 103   # Vertical centre of camera frame (0–207)

# Signature IDs (must match what you trained in PixyMon)
SIG_ORANGE = 1   # Orange ball signature number
SIG_PURPLE = 2   # Purple ball signature number

# Minimum block size to consider a detection valid (filters out noise)
MIN_BLOCK_SIZE = 20  # pixels (width or height)



# PIXY CAMERA FUNCTIONS
# These functions read data from the Pixy2 camera over I2C.
# The Pixy returns detected "blocks" with x, y, width, height, and signature.

def pixy_get_blocks():
    """
    Sends a request to the Pixy2 camera to get detected colour blocks.
    Returns a list of detected blocks, each as a dictionary:
        {
            'sig': int,     # Signature number (1=orange, 2=purple)
            'x': int,       # X centre of block (0-315, 157=centre)
            'y': int,       # Y centre of block (0-207, 103=centre)
            'w': int,       # Width of block in pixels
            'h': int        # Height of block in pixels
        }

    Returns empty list if no blocks are detected or read fails.

    Pixy2 I2C block request protocol:
        Request:  [0xae, 0xc1, 0x20, 0x02, 0x00, 0x07]
        Response: starts with header 0xaf 0xc1, then block data
    """
    blocks = []

    try:
        # Pixy2 "Get Blocks" request packet
        # Byte breakdown: sync(2) + type(0x20) + length(2) + sigmap(0) + maxblocks(7)
        request = bytes([0xae, 0xc1, 0x20, 0x02, 0x00, 0x07])
        pixy.write(0x00, request)  # Send request

        wait(10)  # Short wait for camera to process

        # Read response: header (6 bytes) + up to 7 blocks (14 bytes each)
        raw = pixy.read(0x00, 6 + 7 * 14)

        # Check response header validity
        # Valid response starts with 0xaf 0xc1
        if raw[0] != 0xaf or raw[1] != 0xc1:
            return blocks  # Invalid response

        # Number of bytes in payload
        payload_length = raw[3] | (raw[4] << 8)

        if payload_length == 0:
            return blocks  # No blocks detected

        # Each block is 14 bytes in the payload
        # Block structure (little-endian 16-bit values):
        # [0:2]  = checksum
        # [2:4]  = signature
        # [4:6]  = x centre
        # [6:8]  = y centre
        # [8:10] = width
        # [10:12]= height
        # [12:14]= angle (0 for normal blocks)
        num_blocks = payload_length // 14
        offset = 6  # Skip the 6-byte header

        for i in range(num_blocks):
            block_data = raw[offset: offset + 14]
            if len(block_data) < 14:
                break

            # Unpack 7 unsigned 16-bit integers (little endian)
            chksum, sig, x, y, w, h, angle = ustruct.unpack('<HHHHHHH', block_data)

            # Only add block if it's large enough to be a real ball
            if w >= MIN_BLOCK_SIZE or h >= MIN_BLOCK_SIZE:
                blocks.append({
                    'sig': sig,
                    'x': x,
                    'y': y,
                    'w': w,
                    'h': h
                })

            offset += 14

    except Exception as e:
        # If any I2C error occurs, return empty list gracefully
        pass

    return blocks


def find_ball(signature):
    """
    Searches the list of detected blocks for the first block matching
    the given signature.

    Parameters:
        signature (int): SIG_ORANGE (1) or SIG_PURPLE (2)

    Returns:
        dict or None: The matching block dictionary, or None if not found.
    """
    blocks = pixy_get_blocks()
    for block in blocks:
        if block['sig'] == signature:
            return block
    return None


def find_largest_ball(signature):
    """
    Finds the largest detected block for the given signature.
    Largest = highest area (w * h), meaning closest ball.

    Parameters:
        signature (int): SIG_ORANGE (1) or SIG_PURPLE (2)

    Returns:
        dict or None: The largest matching block, or None if not found.
    """
    blocks = pixy_get_blocks()
    best = None
    best_area = 0

    for block in blocks:
        if block['sig'] == signature:
            area = block['w'] * block['h']
            if area > best_area:
                best_area = area
                best = block

    return best


def is_ball_centred(block):
    """
    Checks if a detected ball block is roughly centred in the camera frame.
    Used to confirm alignment before approaching or kicking.

    Parameters:
        block (dict): A block dict from pixy_get_blocks()

    Returns:
        bool: True if the ball is within ALIGNMENT_THRESHOLD of centre.
    """
    if block is None:
        return False
    return abs(block['x'] - PIXY_X_CENTER) < ALIGNMENT_THRESHOLD


def get_ball_error(block):
    """
    Returns the horizontal error of a ball from the camera centre.
    Positive = ball is to the right of centre.
    Negative = ball is to the left of centre.

    Parameters:
        block (dict): A ball block from pixy_get_blocks()

    Returns:
        int: Pixel error from centre. Returns 0 if block is None.
    """
    if block is None:
        return 0
    return block['x'] - PIXY_X_CENTER