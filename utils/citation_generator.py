# from datetime import datetime


class CitationGenerator:

    @staticmethod
    def generate(papers, style="IEEE"):

        refs = []

        for i, paper in enumerate(papers, start=1):

            title = paper.title

            authors = ", ".join(str(a) for a in paper.authors)

            # --------------------------
            # Year
            # --------------------------

            # published = getattr(paper, "published", None)

            # if published:

            #     if isinstance(published, str):

            #         year = published[:4]

            #     else:

            #         year = str(published.year)

            # else:

            #     year = "n.d."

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
                    f'"{title}," '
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
                    f"arXiv. {url}"
                )

            # --------------------------
            # MLA
            # --------------------------

            elif style == "MLA":

                ref = (
                    f"{authors}. "
                    f'"{title}." '
                    f"arXiv, {year}, {url}."
                )

            # --------------------------
            # BibTeX
            # --------------------------

            elif style == "BibTeX":

                key = paper.paper_id.replace(".", "_")

                ref = f"""@article{{{key},
                        title={{{title}}},
                        author={{{authors}}},
                        year={{{year}}},
                        journal={{arXiv}},
                        url={{{url}}}
                        }}"""

            else:

                ref = title

            refs.append(ref)

        return refs