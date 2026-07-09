class CitationGenerator:

    @staticmethod
    def generate(papers, style="IEEE"):

        refs = []

        for i, paper in enumerate(papers, start=1):

            title = getattr(paper, "title", "")

            authors = ", ".join(str(a) for a in getattr(paper, "authors", []))

            # --------------------------
            # Year
            # --------------------------

            published = getattr(paper, "published", "")

            if published:
                year = str(published)[:4]
            else:
                year = "n.d."

            # --------------------------
            # URL
            # --------------------------

            url = f"https://arxiv.org/abs/{paper.paper_id}"

            # --------------------------
            # IEEE
            # --------------------------

            if style == "IEEE":

                ref = (
                    f"[{i}] {authors}, "
                    f"\"{title},\" "
                    f"arXiv, {year}. "
                    f"Available: {url}"
                )

            # --------------------------
            # APA
            # --------------------------

            elif style == "APA":

                ref = (
                    f"{authors} "
                    f"({year}). "
                    f"{title}. "
                    f"arXiv. "
                    f"{url}"
                )

            # --------------------------
            # MLA
            # --------------------------

            elif style == "MLA":

                ref = (
                    f"{authors}. "
                    f"\"{title}.\" "
                    f"arXiv, {year}. "
                    f"{url}"
                )

            # --------------------------
            # Chicago
            # --------------------------

            elif style == "Chicago":

                ref = (
                    f"{authors}. "
                    f"\"{title}.\" "
                    f"arXiv ({year}). "
                    f"{url}"
                )

            # --------------------------
            # Harvard
            # --------------------------

            elif style == "Harvard":

                ref = (
                    f"{authors} "
                    f"({year}) "
                    f"{title}. "
                    f"Available at: {url}"
                )

            # --------------------------
            # BibTeX
            # --------------------------

            elif style == "BibTeX":

                key = paper.paper_id.replace(".", "_")

                ref = f"""@article{{{key},
  title={{ {title} }},
  author={{ {authors} }},
  year={{ {year} }},
  journal={{arXiv}},
  url={{ {url} }}
}}"""

            else:

                ref = title

            refs.append(ref)

        return refs

    # ============================================================
    # Returns ALL citation styles at once
    # ============================================================

    @staticmethod
    def generate_all(papers):

        return {

            "IEEE": CitationGenerator.generate(
                papers,
                "IEEE"
            ),

            "APA": CitationGenerator.generate(
                papers,
                "APA"
            ),

            "MLA": CitationGenerator.generate(
                papers,
                "MLA"
            ),

            "Chicago": CitationGenerator.generate(
                papers,
                "Chicago"
            ),

            "Harvard": CitationGenerator.generate(
                papers,
                "Harvard"
            ),

            "BibTeX": CitationGenerator.generate(
                papers,
                "BibTeX"
            ),

        }