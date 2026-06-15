import boto3

def main():
    table = boto3.resource('dynamodb', region_name='ap-south-1').Table('LifeGraph')
    items = []
    resp = table.scan()
    items.extend(resp.get('Items', []))
    while 'LastEvaluatedKey' in resp:
        resp = table.scan(ExclusiveStartKey=resp['LastEvaluatedKey'])
        items.extend(resp.get('Items', []))
    
    titles = set()
    for item in items:
        title = item.get('title') or item.get('display_title') or ''
        if 'chicken' in title.lower() or 'breast' in title.lower() or 'poul' in title.lower():
            titles.add(title)
            
    for t in sorted(list(titles)):
        print("-", t)

if __name__ == '__main__':
    main()
