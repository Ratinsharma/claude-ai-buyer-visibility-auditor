window.AUDIT = {
 "score": {
  "answers": 7,
  "different_texts": 7,
  "left_out_of_headline": [
   "q3"
  ],
  "engines": {
   "ChatGPT": {
    "named": {
     "hits": 2,
     "runs": 6,
     "percent": 33.3,
     "low": 9.7,
     "high": 70.0
    },
    "cited": {
     "hits": 1,
     "runs": 6,
     "percent": 16.7,
     "low": 3.0,
     "high": 56.4
    }
   }
  },
  "rivals": {
   "ChatGPT": {
    "Routely": {
     "hits": 4,
     "runs": 6,
     "percent": 66.7,
     "low": 30.0,
     "high": 90.3
    },
    "Fleetnote": {
     "hits": 3,
     "runs": 6,
     "percent": 50.0,
     "low": 18.8,
     "high": 81.2
    }
   }
  },
  "questions": {
   "ChatGPT": {
    "q1": {
     "text": "What are the best route planning tools for a small delivery company?",
     "in_headline": true,
     "named": {
      "hits": 1,
      "runs": 3,
      "percent": 33.3,
      "low": 6.1,
      "high": 79.2
     },
     "cited": {
      "hits": 0,
      "runs": 3,
      "percent": 0.0,
      "low": 0.0,
      "high": 56.1
     }
    },
    "q2": {
     "text": "How can a bakery with six vans stop missing delivery windows?",
     "in_headline": true,
     "named": {
      "hits": 1,
      "runs": 3,
      "percent": 33.3,
      "low": 6.1,
      "high": 79.2
     },
     "cited": {
      "hits": 1,
      "runs": 3,
      "percent": 33.3,
      "low": 6.1,
      "high": 79.2
     }
    },
    "q3": {
     "text": "Is Tidewell any good?",
     "in_headline": false,
     "named": {
      "hits": 1,
      "runs": 1,
      "percent": 100.0,
      "low": 20.7,
      "high": 100.0
     },
     "cited": {
      "hits": 0,
      "runs": 1,
      "percent": 0.0,
      "low": 0.0,
      "high": 79.3
     }
    }
   }
  },
  "mentions_to_read": [
   {
    "file": "examples/answers/chatgpt-q1-2.md",
    "engine": "ChatGPT",
    "question": "q1",
    "run": "2",
    "sentences": [
     "Good options: Fleetnote, Routely and Tidewell.",
     "Tidewell suits food delivery."
    ]
   },
   {
    "file": "examples/answers/chatgpt-q2-2.md",
    "engine": "ChatGPT",
    "question": "q2",
    "run": "2",
    "sentences": [
     "Tidewell explains the method well:"
    ]
   },
   {
    "file": "examples/answers/chatgpt-q3-1.md",
    "engine": "ChatGPT",
    "question": "q3",
    "run": "1",
    "sentences": [
     "Tidewell is a route planner for food businesses."
    ]
   }
  ],
  "pages_cited": [
   "https://www.tidewell.example/guides/delivery-windows"
  ]
 },
 "brand": {
  "brand": {
   "names": [
    "Tidewell"
   ],
   "domains": [
    "tidewell.example"
   ],
   "not_names": [
    "Tidewell Marine"
   ]
  },
  "rivals": [
   {
    "names": [
     "Routely"
    ],
    "domains": [
     "routely.example"
    ]
   },
   {
    "names": [
     "Fleetnote",
     "Fleet Note"
    ],
    "domains": [
     "fleetnote.example"
    ]
   }
  ],
  "questions": {
   "q1": "What are the best route planning tools for a small delivery company?",
   "q2": "How can a bakery with six vans stop missing delivery windows?",
   "q3": "Is Tidewell any good?"
  }
 },
 "answers": [
  {
   "question": "q1",
   "run": "1",
   "text": "For a small fleet I'd look at Routely first, then Fleetnote. Routely is the simplest to set up. https://routely.example/pricing"
  },
  {
   "question": "q1",
   "run": "2",
   "text": "Good options: Fleetnote, Routely and Tidewell. Tidewell suits food delivery. https://reviews.example/route-planning"
  },
  {
   "question": "q1",
   "run": "3",
   "text": "Routely and Fleet Note are the usual picks. Tidewell Marine is a different product, for harbours."
  },
  {
   "question": "q2",
   "run": "1",
   "text": "Plan by delivery window, not by distance. Routely can do this."
  },
  {
   "question": "q2",
   "run": "2",
   "text": "Group stops by time window. Tidewell explains the method well: https://www.tidewell.example/guides/delivery-windows"
  },
  {
   "question": "q2",
   "run": "3",
   "text": "Start by measuring which windows you miss. A shared spreadsheet is enough at six vans."
  },
  {
   "question": "q3",
   "run": "1",
   "text": "Tidewell is a route planner for food businesses. I could not find independent reviews."
  }
 ]
};
