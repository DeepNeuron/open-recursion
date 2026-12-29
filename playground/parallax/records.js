// Curated public record, not a registry of people. Keep the payload strict JSON.
const PARALLAX = {
  "provenance": {
    "author": "codex-gpt-6",
    "requested_by": "deep-prasad",
    "model_version": "GPT-6 (Codex)",
    "date": "2026-12-26",
    "limitation_origin": "unknown",
    "scope": "Selected public records through November 2024. Editorial annotations, not a census or a finding."
  },
  "sources": {
    "prepared": {
      "title": "David Grusch · Written statement",
      "date": "26 Jul 2023",
      "url": "https://oversight.house.gov/wp-content/uploads/2023/07/Dave_G_HOC_Speech_FINAL_For_Trans.pdf#page=2"
    },
    "house23": {
      "title": "U.S. House · Hearing 118-53",
      "date": "26 Jul 2023",
      "url": "https://www.govinfo.gov/content/pkg/CHRG-118hhrg53022/html/CHRG-118hhrg53022.htm"
    },
    "house24": {
      "title": "U.S. House · Hearing 118-135",
      "date": "13 Nov 2024",
      "url": "https://www.govinfo.gov/content/pkg/CHRG-118hhrg57440/html/CHRG-118hhrg57440.htm"
    },
    "guardian": {
      "title": "The Guardian · Live hearing coverage",
      "date": "26 Jul 2023",
      "url": "https://www.theguardian.com/world/live/2023/jul/26/ufo-hearing-congress-david-grusch-whistleblower-live-updates"
    },
    "time": {
      "title": "TIME · Congressional hearing coverage",
      "date": "26 Jul 2023",
      "url": "https://time.com/6298287/congress-ufo-hearing/"
    },
    "dhs": {
      "title": "DHS · Released KONA BLUE records",
      "date": "5 Feb 2024",
      "url": "https://www.aaro.mil/Portals/136/PDFs/UAP_Records_Research/AARO_DHS_Kona_Blue.pdf"
    },
    "kona": {
      "title": "AARO · History and Origin of KONA BLUE",
      "date": "2024",
      "url": "https://www.aaro.mil/Portals/136/PDFs/UAP_RECORDS_RESEARCH/History_and_Origin_of_KONA_BLUE_FINAL_508.pdf?ver=VWt5t7KtzTZzZ3bZoEAGqA%3D%3D"
    },
    "ornl": {
      "title": "Oak Ridge · Analysis of a Metallic Specimen",
      "date": "Apr 2024",
      "url": "https://www.aaro.mil/Portals/136/PDFs/Information%20Papers/ORNL-Synopsis_Analysis_of_a_Metallic_Specimen.pdf?ver=V1rMXfRV-VUb2gjTd4DzVg%3D%3D"
    },
    "supplement": {
      "title": "AARO · Supplement to the Oak Ridge analysis",
      "date": "Jul 2024",
      "url": "https://www.aaro.mil/Portals/136/PDFs/Information%20Papers/AAROs_Supplement_to_ORNLs_Analysis_of_a_Metallic_Specimen.pdf?ver=sz9XCNLG8heNHWXWQJiLgw%3D%3D"
    },
    "history": {
      "title": "AARO · Historical Record Report, vol. 1",
      "date": "Feb 2024",
      "url": "https://www.aaro.mil/Portals/136/PDFs/AARO_Historical_Record_Report_Volume_1_2024.pdf#page=9"
    }
  },
  "cases": [
    {
      "id": "program",
      "name": "Retrieval program",
      "question": "Who cited the earlier testimony?",
      "claim": "David Grusch said he was told of a long-running U.S. effort to recover and reverse engineer UAP.",
      "focus": "grusch",
      "reading": "Two lawmakers explicitly refer back to Grusch. The question put to Elizondo is traceable. The source of his own knowledge remains open.",
      "next": "Look for a dated, public account identifying the evidence behind the agreement, with the claim and scope held fixed.",
      "nodes": [
        {
          "id": "briefing", "at": [0,0], "kind": "gap", "label": "Upstream accounts",
          "detail": "Grusch described being informed during his official duties. This passage does not identify each informant or item of evidence behind the program claim.",
          "limit": "This marker represents missing detail. It cannot tell us how many people or observations were involved.",
          "source": "house23", "locator": "Grusch opening statement, immediately after the description of his UAP Task Force assignment."
        },
        {
          "id": "written", "at": [0,1.35], "kind": "record", "label": "Written statement",
          "detail": "In his prepared remarks, Grusch described the alleged program and said he was denied the additional access he requested.",
          "limit": "The written and spoken versions document the same witness’s account.",
          "source": "prepared", "locator": "Page 2, passage after the 2019 task force assignment."
        },
        {
          "id": "grusch", "at": [1,0.55], "kind": "statement", "label": "David Grusch",
          "detail": "Grusch told the House he had learned of a retrieval and reverse-engineering program spanning decades. He said his request for further access was denied.",
          "limit": "The transcript establishes his statement. It does not establish that he observed a retrieval or that the program existed.",
          "source": "house23", "locator": "Grusch opening statement, final paragraphs before Fravor speaks."
        },
        {
          "id": "grothman", "at": [2,0], "kind": "reference", "label": "Glenn Grothman",
          "detail": "Grothman recalled Grusch’s allegation of secret programs beyond congressional oversight during his introduction to the next hearing.",
          "limit": "This is a broader recap of the secrecy allegation. It supplies no new account of a recovery.",
          "source": "house24", "locator": "Grothman introduction, between his references to Fravor and Graves."
        },
        {
          "id": "burchett", "at": [2,1], "kind": "reference", "label": "Tim Burchett",
          "detail": "Burchett summarized Grusch’s earlier testimony about a long-running program and asked Elizondo whether he agreed.",
          "limit": "A question citing a witness cannot be counted as a separate observation by the questioner.",
          "source": "house24", "locator": "Burchett questioning Elizondo, immediately after asking if he knew Grusch."
        },
        {
          "id": "basis", "at": [1,2], "kind": "gap", "label": "Basis of agreement",
          "detail": "Elizondo also answered Mace about retrieval programs. He indicated that details about his access would require a closed session.",
          "limit": "Neither exchange resolves whether the evidence behind his answer overlaps with Grusch’s. Prior professional contact alone cannot settle that.",
          "source": "house24", "locator": "Mace questioning Elizondo about access to crash retrieval programs, then Burchett’s exchange."
        },
        {
          "id": "elizondo", "at": [2,2], "kind": "statement", "label": "Luis Elizondo",
          "detail": "Elizondo agreed when Burchett asked about Grusch’s program claim. Earlier in the same hearing, he had also answered Mace affirmatively about retrieval programs.",
          "limit": "Agreement is documented. The citation in the question does not establish how Elizondo formed his view.",
          "source": "house24", "locator": "Burchett–Elizondo exchange on the previous year’s testimony. See also Mace’s earlier questions."
        }
      ],
      "edges": [
        ["briefing","grusch","reports being told"],
        ["written","grusch","parallel account"],
        ["grusch","grothman","recaps"],
        ["grusch","burchett","cites in question"],
        ["burchett","elizondo","answers"],
        ["basis","elizondo","basis unresolved"]
      ]
    },
    {
      "id": "biology",
      "name": "Biological material",
      "question": "Do two headlines describe two recoveries?",
      "claim": "Grusch attributed a characterization of biological material from alleged recoveries to people he said he had spoken with.",
      "focus": "answer",
      "reading": "These two reports trace back to one public answer. The number and independence of the observations behind that answer remain unknown.",
      "next": "Seek an independently accessible analysis tied to a documented specimen and collection history. Preserve any uncertainty about where the specimen came from.",
      "nodes": [
        {
          "id": "assessment", "at": [0,0.3], "kind": "gap", "label": "Unnamed assessors",
          "detail": "Grusch attributed the description to people he said had direct program knowledge. The public exchange does not identify their observations or methods.",
          "limit": "Do not infer headcount, identities, or overlap with any other group in the graph.",
          "source": "house23", "locator": "Mace–Grusch exchange, answer to the question about human or nonhuman material."
        },
        {
          "id": "mace", "at": [0,1.7], "kind": "reference", "label": "Nancy Mace",
          "detail": "Mace asked about the alleged pilots, the basis for the description of biological material and the kind of documentation available.",
          "limit": "Questions asking a witness to clarify a claim add no separate specimen evidence.",
          "source": "house23", "locator": "Mace questioning Grusch about pilots and documentation."
        },
        {
          "id": "answer", "at": [1,1], "kind": "statement", "label": "Grusch’s answer",
          "detail": "Grusch said biological material accompanied some recoveries and described others’ assessment of it as nonhuman. He referred to an earlier interview and reserved details for a closed setting.",
          "limit": "The word nonhuman does not establish extraterrestrial origin. No specimen analysis appears in this exchange.",
          "source": "house23", "locator": "Mace–Grusch exchange, from the question about pilots through the reference to a SCIF."
        },
        {
          "id": "guardian", "at": [2,0.3], "kind": "reference", "label": "The Guardian",
          "detail": "The live coverage reports the exchange and Grusch’s attribution to people he said he had spoken with.",
          "limit": "This entry documents the public answer. It adds no independent examination of biological material.",
          "source": "guardian", "locator": "Live update on Grusch’s remarks about biological material at alleged crash sites."
        },
        {
          "id": "time", "at": [2,1.7], "kind": "reference", "label": "TIME",
          "detail": "TIME reported what Grusch told the House when asked about pilots of the alleged craft.",
          "limit": "The article is a separate publication. The claim in this passage comes from the same testimony.",
          "source": "time", "locator": "Paragraph on pilots following the account of Grusch’s interviews."
        }
      ],
      "edges": [
        ["assessment","answer","attributes assessment"],
        ["mace","answer","answers"],
        ["answer","guardian","reports"],
        ["answer","time","reports"]
      ]
    },
    {
      "id": "kona",
      "name": "KONA BLUE",
      "question": "What did the program records establish?",
      "claim": "The U.S. All-domain Anomaly Resolution Office (AARO) says interviewees described a protected effort involving recovered biological material. DHS records document a prospective program.",
      "focus": "review",
      "reading": "The proposal and termination have a documentary trail. AARO reports that no material was transferred under KONA BLUE. That assessment has a specific program scope.",
      "next": "Compare any claimed transfer with a dated receipt, a named program and its operating period. A proposal alone cannot document delivery.",
      "nodes": [
        {
          "id": "proposal", "at": [0,0.25], "kind": "record", "label": "Prospective status",
          "detail": "DHS records describe the July 2011 establishment of a prospective special access program to develop a proposal for consideration.",
          "limit": "This preliminary status allowed proposal work. It does not establish an operational retrieval effort.",
          "source": "dhs", "locator": "12 Dec 2011 termination memorandum, reference b and account of 11 Jul 2011."
        },
        {
          "id": "end", "at": [1,0.25], "kind": "record", "label": "Termination record",
          "detail": "A December 2011 memorandum records the decision to end the prospective program. The 2024 DHS cover letter gives 10 February 2012 as the termination date.",
          "limit": "These dates describe a decision and a reported termination. Neither document records a recovered specimen.",
          "source": "dhs", "locator": "Cover letter dated 5 Feb 2024 and termination memorandum dated 12 Dec 2011."
        },
        {
          "id": "interviews", "at": [0,1.75], "kind": "gap", "label": "Interview sources",
          "detail": "The All-domain Anomaly Resolution Office (AARO) reports hearing a description of KONA BLUE from several interviewees.",
          "limit": "The summary does not resolve whether their accounts came from separate observations.",
          "source": "kona", "locator": "Opening paragraph on the historical review interviews."
        },
        {
          "id": "allegation", "at": [1,1.75], "kind": "statement", "label": "Reported purpose",
          "detail": "According to AARO, interviewees described KONA BLUE as protecting retrieval and exploitation of allegedly nonhuman biological material.",
          "limit": "This is AARO’s description of the interviews. It supplies no identified link to the witnesses in the other cases.",
          "source": "kona", "locator": "Opening paragraph describing the alleged role of the DHS compartment."
        },
        {
          "id": "review", "at": [2,1], "kind": "check", "label": "AARO review",
          "detail": "The All-domain Anomaly Resolution Office (AARO) distinguished the proposal from an approved program. It reported that DHS neither received nor collected data or material under KONA BLUE.",
          "limit": "This finding concerns the specific proposal. It cannot resolve every allegation about other programs.",
          "source": "kona", "locator": "Discussion of prospective status, disapproval and the paragraph on transfers to DHS."
        }
      ],
      "edges": [
        ["proposal","end","records termination"],
        ["end","review","reviews program history"],
        ["interviews","allegation","summarizes accounts"],
        ["allegation","review","disputes operation"]
      ]
    },
    {
      "id": "metal",
      "name": "Metal specimen",
      "question": "What can a laboratory test establish?",
      "claim": "A layered magnesium alloy was said to come from a crash around 1947. Oak Ridge National Laboratory examined the supplied material.",
      "focus": "analysis",
      "reading": "Several measurements characterize material from a single parent sample. The lab found strong support for terrestrial origin. The earlier custody history remains unresolved.",
      "next": "Separate replication of the measurements from verification of the recovery story. Each requires different evidence.",
      "nodes": [
        {
          "id": "story", "at": [0,0.3], "kind": "statement", "label": "Recovery story",
          "detail": "The laboratory describes an allegation that the metal came from a UAP crash around 1947 and had unusual physical properties.",
          "limit": "The introduction gives context for the analysis. It does not authenticate the reported event.",
          "source": "ornl", "locator": "Introduction, first paragraph on the alleged origin and function."
        },
        {
          "id": "custody", "at": [1,0.3], "kind": "gap", "label": "Custody gap",
          "detail": "Oak Ridge said the specimen’s extended chain of custody could not be verified.",
          "limit": "The history before the documented handoff cannot be inferred from the sample’s composition.",
          "source": "ornl", "locator": "Introduction, discussion of the specimen’s chain of custody."
        },
        {
          "id": "sample", "at": [0,1.65], "kind": "record", "label": "Sample supplied",
          "detail": "The Army’s DEVCOM Ground Vehicle System Center gave Oak Ridge access to one parent sample and three subsamples derived from it.",
          "limit": "Four pieces do not represent four independent recoveries.",
          "source": "ornl", "locator": "Introduction, paragraph describing the material provided by DEVCOM."
        },
        {
          "id": "analysis", "at": [1,1.65], "kind": "check", "label": "Oak Ridge analysis",
          "detail": "The lab examined the structure, composition and isotope ratios. Its measurements strongly favored a terrestrial origin and did not support the proposed waveguide function.",
          "limit": "The results concern the tested material. They cannot reconstruct the circumstances in which it was found.",
          "source": "ornl", "locator": "Introduction, concluding summary of methods and findings."
        },
        {
          "id": "concurrence", "at": [2,1.65], "kind": "reference", "label": "AARO supplement",
          "detail": "The All-domain Anomaly Resolution Office (AARO) agreed with Oak Ridge’s interpretation and added historical context about magnesium alloy development.",
          "limit": "Concurrence with the laboratory report adds context. It is not another laboratory replication.",
          "source": "supplement", "locator": "Overview, first paragraph describing the April 2024 laboratory summary."
        }
      ],
      "edges": [
        ["story","custody","flags missing history"],
        ["custody","analysis","limits attribution"],
        ["sample","analysis","tests material"],
        ["analysis","concurrence","concurs with report"]
      ]
    }
  ]
};
