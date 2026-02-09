
## Glossary

- CP-AM-MAG: Cyber-Physical Application Module Magazine
- CP-F-LINEAR: Cyber-Physical Factory Base Module Linear
- CP-F-BRANCH: Cyber-Physical Factory Base Module Branch
- CP-F-ASRS32: Cyber-Physical Factory Automatic Storage and Retrieval System

### CP-AM-MAG

#### Error Name: The "No pallet present." Error

**Pre-condition**: A CP-F-LINEAR or CP-F-BRANCH equipped with a CP-AM-MAG. Phone case assembly orders are scheduled and started.

**Error Description**: The conveyor transport a carrier until it is catched by a stopper in the CP-F base module. The CP-AM-MAG will hault and cease to proceed to programmed workpiece releasing process. On the CP-F base module's HMI, an error message will show up (Ref: images/CP-AM-MAG HMI no_pallet_present_error.HEIC). 

**Possible Root Cause**: 
1. The pallet has been removed from the carrier before being sent to the CP-AM-MAG.
2. Sensor malfunction.

**Fixing**:
1. Confirm the fault on the CP-F base module HMI. Verify the red Interactive Error Message banner displays: “No pallet present! Check pallet/sensor BG7.” (Ref: images/CP-AM-MAG HMI no_pallet_present_error.HEIC)
2. Verify the root cause via CP-AM-MAG I/O status (BG7). Check the CP-AM-MAG I/O module LED for tag BG7:
    - Pallet present but BG7 LED OFF: this indicates a false-negative pallet detection (likely BG7 sensor fault/misalignment/wiring issue). As a temporary workaround, press Ignore on the HMI to proceed, and report to the lab manager with: (i) sensor tag (BG7), (ii) application module (CP-AM-MAG), and (iii) base module (CP-F).
     - Pallet absent and BG7 LED OFF: this is consistent with a missing pallet. Continue to Step 3.
3. Obtain an empty pallet. Fetch a pallet without any workpiece. Ensure the two grasping lugs (pickup knobs) face upward to maintain compatibility with the ASRS pickup interface.
4. Load and correctly orient the pallet on the carrier. Position the pallet so the edge closest to the grasping lugs faces outward (toward the accessible side of the carrier). Lower the pallet into the carrier’s locating features and ensure the underside grooves fully engage with the carrier guides; correct seating is indicated by a positive “seat”/registration feel and a flush, stable fit.
5. Retry the operation and verify clearance. After confirming the pallet is seated, press Repeat on the HMI. If the CP-AM-MAG module releases a workpiece onto the pallet, the “No Pallet Present” fault is cleared and normal operation can resume.

#### Error Name: The "Front cover already present!" Error

**Pre-condition**: A CP-F-LINEAR or CP-F-BRANCH equipped with a CP-AM-MAG. Phone case assembly orders are scheduled and started.

**Error Description**: The conveyor transport a carrier until it is catched by a stopper in the CP-F base module. The CP-AM-MAG will hault and cease to proceed to programmed workpiece releasing process. On the CP-F base module's HMI, an error message will show up (Ref: images/CP-AM-MAG HMI front_cover_already_present_error.HEIC). 

**Possible Root Cause**: 
1. A workpiece was already present on the pallet (mounted on the carrier) before the carrier arrived at the CP-AM-MAG.
2. Sensor malfunction.

**Fixing**:
1. Confirm the fault on the CP-F base module HMI. Verify the red Interactive Error Message banner displays: “Front cover already present! Check workpiece/sensor BG8.” (Ref: images/CP-AM-MAG IO front_cover_already_present_error.HEIC)
2. Verify the root cause via CP-AM-MAG I/O status (BG8). Check the CP-AM-MAG I/O module LED for tag BG8:
    - No workpiece present but BG8 LED ON: this indicates a false-positive part detection (likely BG8 sensor fault/misalignment/contamination/wiring issue). As a temporary workaround, press Ignore on the HMI to proceed, and report to the lab manager with: (i) sensor tag (BG8), (ii) application module (CP-AM-MAG), and (iii) base module (CP-F).
    - Workpiece present and BG8 LED ON: this is consistent with an actual part present at the station. Continue to Step 3.
3. Clear the station and reset the cycle. With the pallet-on-carrier stopped and indexed under the module, carefully remove the workpiece from the pallet. Confirm that BG8 switches OFF (no part detected). Then press Repeat on the CP-F base module HMI to resume the sequence; the “Front cover already present” fault should clear once BG8 is OFF and the cycle is retried.


#### Error Name: The "Magazine is empty!" Error

**Pre-condition**: A CP-F-LINEAR or CP-F-BRANCH equipped with a CP-AM-MAG. Phone case assembly orders are scheduled and started.

**Error Description**: The conveyor transport a carrier until it is catched by a stopper in the CP-F base module. The CP-AM-MAG will hault and cease to proceed to programmed workpiece releasing process. On the CP-F base module's HMI, an error message will show up (Ref: images/CP-AM-MAG HMI magazine_is_empty_error.HEIC). 

**Possible Root Cause**: 
1. The CP-AM-MAG has run out of available workpieces.
2. Sensor malfunction.

**Fixing**:
1. Confirm the fault on the CP-F base module HMI. Verify the red Interactive Error Message banner displays: “Magazine is empty! Please refill or check sensor BG5.” (Ref: images/CP-AM-MAG HMI magazine_is_empty_error.HEIC)

2. Verify the root cause via CP-AM-MAG I/O status (BG5). Check the CP-AM-MAG I/O module LED for tag BG5:
    - Workpieces present in the magazine but BG5 LED OFF: this indicates incorrect “empty” detection (i.e., the module is not detecting parts when parts are present), suggesting a BG5 sensor fault/misalignment/contamination/wiring issue. As a temporary workaround, press Ignore on the HMI to proceed, and report to the lab manager with: (i) sensor tag (BG5), (ii) application module (CP-AM-MAG), and (iii) base module (CP-F).
    - No workpieces present and BG5 LED OFF: this is consistent with an empty magazine. Continue to Step 3.

3. Refill the magazine and verify detection. Confirm the required workpiece type/model with the lab manager, then retrieve approved parts. Load workpieces one-by-one into the CP-AM-MAG magazine slots, ensuring the quantity supports the upcoming production demand. Verify that BG5 switches ON (parts present and detected). Once BG5 is ON, press Repeat on the CP-F base module HMI to resume the cycle and reattempt the release sequence; the fault should clear.