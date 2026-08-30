import re


class ScoreParser:

    def parse(self, ocr_results):
        parsed_data = {
            "player": None,
            "score": None
        }

        if not ocr_results:
            return parsed_data

        texts = [item["text"].strip() for item in ocr_results if item.get("text")]

        # List of noise strings / artifacts to ignore (all uppercase)
        NOISE = {
            "TT", "TTL", "OPEN", "OPEN!", "OPEY", "STRIKE", "STRIKE:",
            "BRUNSWICK", "BRUNSWICKB", "NEDO", "NEDO."
        }

        # Find first valid player name (alphabetic, length >= 3, not noise)
        for text in texts:
            clean = re.sub(r'[^A-Za-z]', '', text)
            if len(clean) >= 3 and clean.upper() not in NOISE:
                parsed_data["player"] = clean.upper()
                break

        # Extract numeric scores (0 to 300 only)
        scores = []
        for text in texts:
            # Find numbers embedded in text
            nums = re.findall(r"\d+", text)
            for num_str in nums:
                val = int(num_str)
                if 0 <= val <= 300:
                    scores.append(val)
                elif val > 300:
                    # If digits are concatenated like 2533, try 2-digit numbers
                    sub_nums = [int(n) for n in re.findall(r"\d{1,2}", num_str) if 0 <= int(n) <= 300]
                    scores.extend(sub_nums)

        if scores:
            parsed_data["score"] = scores[-1]

        return parsed_data