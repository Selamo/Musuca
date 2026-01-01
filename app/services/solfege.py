import music21
from typing import List, Dict, Any, Optional

class SolfegeService:
    def __init__(self):
        self.syllables = {
            1: 'do', 2: 're', 3: 'mi', 4: 'fa',
            5: 'sol', 6: 'la', 7: 'ti'
        }
        # Chromatic handling (sharps/flats) could be added here (e.g., di, ri, me, te)

    def get_solfege(self, note_name: str, key_str: str) -> str:
        """
        Convert a note name (e.g., 'C4') to a solfege syllable given a key (e.g., 'C major').
        """
        try:
            # Parse key
            if ' ' in key_str:
                tonic_name, mode = key_str.split(' ', 1)
            else:
                tonic_name, mode = key_str, 'major' # default

            k = music21.key.Key(tonic_name, mode)
            n = music21.note.Note(note_name)
            
            # music21 scale degree: 1 for tonic, 2 for supertonic, etc.
            # getScaleDegreeFromPitch returns (degree, accidental) or None
            # Actually, standard music21 call:
            degree = k.getScaleDegreeAndAccidentalFromPitch(n.pitch)
            
            if degree and degree[0] is not None:
                scale_degree = degree[0]
                accidental = degree[1] # accidental object or None
                
                # Basic mapping
                base_syllable = self.syllables.get(scale_degree, '?')
                
                # Handle chromatic alterations for simple solfege
                # (di, ri, fi, si, li) for sharps
                # (ra, me, se, le, te) for flats
                if accidental:
                    alter = accidental.alter # +1.0 for sharp, -1.0 for flat
                    if alter == 1.0:
                        if base_syllable == 'do': return 'di'
                        if base_syllable == 're': return 'ri'
                        if base_syllable == 'fa': return 'fi'
                        if base_syllable == 'sol': return 'si'
                        if base_syllable == 'la': return 'li'
                    elif alter == -1.0:
                        if base_syllable == 're': return 'ra'
                        if base_syllable == 'mi': return 'me'
                        if base_syllable == 'sol': return 'se'
                        if base_syllable == 'la': return 'le'
                        if base_syllable == 'ti': return 'te'
                
                return base_syllable
            else:
                # Out of scale or complex
                return "?"
                
        except Exception as e:
            print(f"Solfege error: {e}")
            return "?"

    def process_sequence(self, notes: List[Dict[str, Any]], key: str) -> List[Dict[str, Any]]:
        """Add solfege syllables to a list of note dictionaries."""
        for note in notes:
            if note.get("type") == "note":
                note["solfege"] = self.get_solfege(note["pitch"], key)
        return notes

solfege_service = SolfegeService()
