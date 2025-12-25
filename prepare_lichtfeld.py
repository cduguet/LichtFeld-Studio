import json
import os
import numpy as np
from scipy.spatial.transform import Rotation as R
import sys

def prepare_lichtfeld(data_dir):
    poses_path = os.path.join(data_dir, "poses.json")
    if not os.path.exists(poses_path):
        print(f"Error: {poses_path} not found.")
        return

    with open(poses_path, "r") as f:
        poses = json.load(f)

    frames = []
    
    for filename, pose_data in poses.items():
        # w, x, y, z
        quat = pose_data["rotation_quaternion"]
        trans = pose_data["translation"]
        
        # Scipy expects x, y, z, w
        # pose_data has w, x, y, z
        scipy_quat = [quat[1], quat[2], quat[3], quat[0]]
        
        rot_mat = R.from_quat(scipy_quat).as_matrix()
        
        # Construct 4x4 matrix
        c2w = np.eye(4)
        c2w[:3, :3] = rot_mat
        c2w[:3, 3] = trans
        
        frame = {
            "file_path": f"images/{filename}",
            "transform_matrix": c2w.tolist()
        }
        frames.append(frame)
        
    out_json = {
        "frames": frames
    }
    
    out_path = os.path.join(data_dir, "transforms.json")
    with open(out_path, "w") as f:
        json.dump(out_json, f, indent=4)
        
    print(f"Written {len(frames)} frames to {out_path}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python prepare_lichtfeld.py <data_dir>")
        sys.exit(1)
    prepare_lichtfeld(sys.argv[1])