db.singer.aggregate([
  {$match: {Country: "France"}},
  {$group: {
    _id: null,
    avgAge: {$avg: "$Age"},
    minAge: {$min: "$Age"},
    maxAge: {$max: "$Age"}
  }}
]).forEach(doc => printjson(doc))
