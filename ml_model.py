class MLConverter:

    def predict_translation(self, line):

        if "System.out.println" in line:
            return "print"

        if "Scanner" in line:
            return "input"

        if "for(" in line:
            return "for_loop"

        if "while(" in line:
            return "while_loop"

        return "unknown"