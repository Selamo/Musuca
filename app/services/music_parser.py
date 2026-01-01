import music21
from typing import Dict, Any, List

class MusicParserService:
    def parse_musicxml(self, file_path: str) -> Dict[str, Any]:
        """
        Parse a MusicXML file and return a structured representation.
        """
        try:
            score = music21.converter.parse(file_path)
            
            # Extract basic metadata
            metadata = {
                "title": score.metadata.title if score.metadata else "Unknown",
                "composer": score.metadata.composer if score.metadata else "Unknown",
            }
            
            parts_data = []
            features = {}

            # Analyze Key and Time Signature from the first part (usually sufficient)
            key = score.analyze('key')
            features['key'] = f"{key.tonic.name} {key.mode}"
            features['key_signature'] = key.sharps # number of sharps/flats
            
            time_sigs = score.flat.getElementsByClass('TimeSignature')
            if time_sigs:
                features['time_signature'] = time_sigs[0].ratioString
            
            # Extract parts
            for part in score.parts:
                part_info = self._process_part(part)
                parts_data.append(part_info)
                
            return {
                "metadata": metadata,
                "features": features,
                "parts": parts_data,
                "raw_musicxml_path": file_path
            }
            
        except Exception as e:
            raise ValueError(f"Failed to parse MusicXML: {str(e)}")

    def _process_part(self, part) -> Dict[str, Any]:
        """Process a single part to extract notes and lyrics."""
        part_name = part.partName or "Unknown Part"
        notes_data = []
        
        # Flatten part to get elements in order
        for element in part.flat.notesAndRests:
            if isinstance(element, music21.note.Note):
                notes_data.append({
                    "type": "note",
                    "pitch": element.pitch.nameWithOctave,
                    "midi": element.pitch.midi,
                    "duration": element.duration.quarterLength,
                    "lyric": element.lyric if element.lyric else None
                })
            elif isinstance(element, music21.note.Rest):
                notes_data.append({
                    "type": "rest",
                    "duration": element.duration.quarterLength
                })
                
        return {
            "name": part_name,
            "notes": notes_data
        }

music_parser = MusicParserService()
