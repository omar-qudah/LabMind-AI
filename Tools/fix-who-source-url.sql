-- Metadata correction only; original licensed PDF and indexed passages are unchanged.
UPDATE s SET Url = 'https://www.who.int/publications/i/item/9789240011311'
FROM DocumentSources s
JOIN Documents d ON d.SourceId = s.Id
WHERE d.Title = 'WHO Laboratory biosafety manual fourth edition'
AND s.Url = 'https://iris.who.int/server/api/core/bitstreams/41034b03-94b4-4fd6-9c6b-7662117127ac/content';
